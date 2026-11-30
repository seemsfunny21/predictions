-- Admin-entered daily outcomes.
-- Real-world markets remain pending until an administrator confirms every result.
-- Ticket settlement and ledger crediting are performed atomically and idempotently.

create or replace function public.predictions_finish_ready(p_at timestamptz)
returns void
language plpgsql
set search_path to ''
as $function$
declare
 d date := (p_at at time zone 'Europe/Athens')::date;
 e record;
 t record;
 paidval bigint;
begin
 perform pg_advisory_xact_lock(542602,1);

 for e in
  select ev.id,ev.worker_id,r.target_date
  from public.predictions_events ev
  join public.predictions_rounds r using(open_date)
  where ev.settled_at is null
    and ev.kind='attendance'
    and r.target_date<=d
    and not public.predictions_eligible(ev.worker_id,r.target_date)
  order by ev.id
 loop
  update public.predictions_events
  set result=null,settled_at=p_at
  where id=e.id and settled_at is null;
 end loop;

 for t in
  select q.id,q.account_id
  from public.predictions_tickets q
  where q.settled_at is null
    and exists(select 1 from public.predictions_picks p where p.ticket_id=q.id)
    and not exists(
      select 1
      from public.predictions_picks p
      join public.predictions_events ev on ev.id=p.event_id
      where p.ticket_id=q.id and ev.settled_at is null
    )
  order by q.id
  for update
 loop
  paidval:=public.predictions_payout(t.id);
  update public.predictions_accounts set chips=chips+paidval where id=t.account_id;
  update public.predictions_tickets set paid=paidval,settled_at=p_at where id=t.id and settled_at is null;
  if found then
   insert into public.predictions_ledger(account_id,amount,reason,reference)
   values(t.account_id,paidval,'settlement',t.id::text);
  end if;
 end loop;
end
$function$;

create or replace function public.predictions_admin_settle_day(
 p_actor uuid,
 p_target_date date,
 p_results jsonb,
 p_request uuid,
 p_admin_hash text
)
returns jsonb
language plpgsql
set search_path to ''
as $function$
declare
 local_at timestamp := clock_timestamp() at time zone 'Europe/Athens';
 pending_count integer;
 result_count integer;
 e record;
 item jsonb;
 result_value text;
 t record;
 paid_value bigint;
 settled_tickets integer := 0;
 total_paid bigint := 0;
 at_time timestamptz := clock_timestamp();
begin
 perform pg_advisory_xact_lock(542602,1);

 if not exists(
  select 1 from public.predictions_accounts
  where id=p_actor and is_admin and status='approved' and pin_hash=p_admin_hash
 ) then raise exception 'Δεν επιτρέπεται.'; end if;
 if p_target_date is null or p_request is null or jsonb_typeof(p_results) is distinct from 'array' then
  raise exception 'Άκυρη καταχώριση αποτελεσμάτων.';
 end if;
 if p_target_date>local_at::date or (p_target_date=local_at::date and local_at::time<time '17:00') then
  raise exception 'Η οριστικοποίηση επιτρέπεται από τις 17:00 και μετά.';
 end if;

 if exists(
  select 1 from public.predictions_audit
  where actor_id=p_actor and action='settle_results'
    and details->>'request_id'=p_request::text
 ) then
  return jsonb_build_object('ok',true,'duplicate',true);
 end if;

 select count(*) into pending_count
 from public.predictions_events e
 join public.predictions_rounds r using(open_date)
 where r.target_date=p_target_date and e.settled_at is null;

 result_count:=jsonb_array_length(p_results);
 if pending_count=0 or result_count<>pending_count then
  raise exception 'Πρέπει να καταχωριστούν όλα τα εκκρεμή αποτελέσματα της ημέρας.';
 end if;
 if (select count(distinct x->>'event_id') from jsonb_array_elements(p_results) x)<>result_count then
  raise exception 'Υπάρχουν διπλές ερωτήσεις στην καταχώριση.';
 end if;

 for e in
  select ev.id,ev.options
  from public.predictions_events ev
  join public.predictions_rounds r using(open_date)
  where r.target_date=p_target_date and ev.settled_at is null
  order by ev.id
  for update of ev
 loop
  select x into item
  from jsonb_array_elements(p_results) x
  where x->>'event_id'=e.id::text;
  if item is null or not (item ? 'result') then
   raise exception 'Λείπει αποτέλεσμα για μία ή περισσότερες ερωτήσεις.';
  end if;
  result_value:=item->>'result';
  if result_value is not null and not exists(
   select 1 from jsonb_array_elements(e.options) opt where opt->>'key'=result_value
  ) then
   raise exception 'Μη έγκυρο αποτέλεσμα για ερώτηση.';
  end if;
  update public.predictions_events
  set result=result_value,settled_at=at_time
  where id=e.id and settled_at is null;
 end loop;

 for t in
  select q.id,q.account_id
  from public.predictions_tickets q
  where q.settled_at is null
    and exists(select 1 from public.predictions_picks p where p.ticket_id=q.id)
    and not exists(
      select 1 from public.predictions_picks p
      join public.predictions_events ev on ev.id=p.event_id
      where p.ticket_id=q.id and ev.settled_at is null
    )
  order by q.id
  for update
 loop
  paid_value:=public.predictions_payout(t.id);
  update public.predictions_accounts set chips=chips+paid_value where id=t.account_id;
  update public.predictions_tickets set paid=paid_value,settled_at=at_time
  where id=t.id and settled_at is null;
  if found then
   insert into public.predictions_ledger(account_id,amount,reason,reference)
   values(t.account_id,paid_value,'settlement',t.id::text);
   settled_tickets:=settled_tickets+1;
   total_paid:=total_paid+paid_value;
  end if;
 end loop;

 insert into public.predictions_audit(actor_id,action,details)
 values(p_actor,'settle_results',jsonb_build_object(
  'request_id',p_request,'target_date',p_target_date,
  'event_count',result_count,'ticket_count',settled_tickets,'total_paid',total_paid
 ));

 return jsonb_build_object('ok',true,'target_date',p_target_date,
  'event_count',result_count,'ticket_count',settled_tickets,'total_paid',total_paid);
end
$function$;

revoke execute on function public.predictions_admin_settle_day(uuid,date,jsonb,uuid,text) from public, anon, authenticated;
grant execute on function public.predictions_admin_settle_day(uuid,date,jsonb,uuid,text) to service_role;

do $block$
declare v text;
begin
 v:=pg_get_functiondef('public.predictions_game_state(uuid)'::regprocedure);
 if position('where e.open_date=d or r.target_date>=d and e.open_date<=d' in v)=0 then
  raise exception 'Unexpected predictions_game_state definition; no change applied.';
 end if;
 v:=replace(v,
  'where e.open_date=d or r.target_date>=d and e.open_date<=d',
  'where e.open_date=d or (r.target_date>=d and e.open_date<=d) or (e.settled_at is null and r.target_date<d)');
 execute v;
end
$block$;
