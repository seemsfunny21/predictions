alter table public.predictions_settings
  add column if not exists casino_daily_wager_limit integer not null default 500;

do $$
begin
  if not exists (
    select 1 from pg_constraint
    where conname = 'predictions_settings_casino_daily_wager_limit_check'
      and conrelid = 'public.predictions_settings'::regclass
  ) then
    alter table public.predictions_settings
      add constraint predictions_settings_casino_daily_wager_limit_check
      check (casino_daily_wager_limit between 100 and 2000);
  end if;
end $$;

drop function if exists public.predictions_admin_economy(uuid,integer,numeric,boolean,text,text);
CREATE OR REPLACE FUNCTION public.predictions_admin_economy(p_actor uuid, p_weekly integer DEFAULT NULL::integer, p_pace numeric DEFAULT NULL::numeric, p_apply boolean DEFAULT false, p_expected text DEFAULT NULL::text, p_admin_hash text DEFAULT NULL::text, p_casino_limit integer DEFAULT NULL::integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare cfg public.predictions_settings%rowtype; a public.predictions_accounts%rowtype; credit integer; pace numeric; casino_limit integer; old_scale numeric; new_scale numeric; fingerprint text; items jsonb; samples jsonb; old_total bigint; new_total bigint; count_items integer; typical numeric; members integer; settled integer;
begin
 perform pg_advisory_xact_lock(542602,1);
 select * into a from public.predictions_accounts where id=p_actor and status='approved' and is_admin;
 if not found then raise exception 'Απαιτείται Admin.';end if;
 select * into strict cfg from public.predictions_settings where singleton for update;
 credit:=coalesce(p_weekly,cfg.weekly_credit); pace:=coalesce(p_pace,cfg.price_pace); casino_limit:=coalesce(p_casino_limit,cfg.casino_daily_wager_limit);
 if credit not between 500 and 5000 or pace not between 1 and 3 or pace<>round(pace,2) or casino_limit not between 100 and 2000 then raise exception 'Μη έγκυρο πλάνο.';end if;
 old_scale:=cfg.weekly_credit::numeric/1000*cfg.price_pace;new_scale:=credit::numeric/1000*pace;
 select md5(jsonb_build_array(cfg.weekly_credit,cfg.price_pace,cfg.casino_daily_wager_limit,cfg.economy_revision,credit,pace,casino_limit,coalesce(jsonb_agg(jsonb_build_array(code,price,economy_base_price,active) order by code),'[]'))::text) into fingerprint from public.predictions_shop_items;
 with base as (select code,name,price,case when economy_base_price is null or round(economy_base_price*old_scale)<>price then price/old_scale else economy_base_price end as base from public.predictions_shop_items),
 proposed as (select code,name,price as old_price,greatest(1,round(base*new_scale))::bigint as new_price,base from base)
 select coalesce(jsonb_agg(to_jsonb(proposed) order by old_price,code),'[]'),coalesce(sum(old_price),0),coalesce(sum(new_price),0),count(*) into items,old_total,new_total,count_items from proposed;
 if exists(select 1 from jsonb_to_recordset(items) as v(new_price bigint) where new_price>1000000) then raise exception 'Το πλάνο υπερβαίνει το όριο τιμών.';end if;
 select count(*),coalesce(sum(n),0),coalesce(round((percentile_cont(.5) within group(order by net))::numeric/4),0) into members,settled,typical from
 (select t.account_id,count(*) n,sum(t.paid-t.stake) net from public.predictions_tickets t join public.predictions_accounts a2 on a2.id=t.account_id where t.settled_at>=now()-interval '28 days' and a2.status='approved' and not a2.is_bot group by t.account_id) x;
 select coalesce(jsonb_agg(to_jsonb(v) order by v.old_price,v.code),'[]') into samples from (select code,name,old_price,new_price from jsonb_to_recordset(items) as j(code text,name text,old_price bigint,new_price bigint) order by old_price limit 8)v;
 if p_apply then
  if p_admin_hash is distinct from a.pin_hash then raise exception 'Απαιτείται επαλήθευση Admin.';end if;
  if p_expected is distinct from fingerprint then raise exception 'Το πλάνο άλλαξε. Κάνε νέα προεπισκόπηση.';end if;
  if credit<>cfg.weekly_credit or pace<>cfg.price_pace then
   update public.predictions_shop_items s set price=v.new_price::integer,economy_base_price=v.base from jsonb_to_recordset(items) as v(code text,new_price bigint,base numeric) where s.code=v.code;
  end if;
  if credit<>cfg.weekly_credit or pace<>cfg.price_pace or casino_limit<>cfg.casino_daily_wager_limit then
   update public.predictions_settings set weekly_credit=credit,price_pace=pace,casino_daily_wager_limit=casino_limit,economy_revision=economy_revision+1 where singleton;
   insert into public.predictions_audit(actor_id,target_id,action,details) values(a.id,a.id,'economy_plan',jsonb_build_object('old_weekly',cfg.weekly_credit,'weekly',credit,'old_pace',cfg.price_pace,'pace',pace,'old_casino_daily_limit',cfg.casino_daily_wager_limit,'casino_daily_limit',casino_limit,'catalog_items',count_items));
  end if;
 end if;
 return jsonb_build_object('ok',true,'current_weekly',cfg.weekly_credit,'current_pace',cfg.price_pace,'current_casino_limit',cfg.casino_daily_wager_limit,'weekly',credit,'pace',pace,'casino_limit',casino_limit,'fingerprint',fingerprint,'items',count_items,'old_total',old_total,'new_total',new_total,'samples',samples,'median_weekly_net',typical,'sample_members',members,'sample_tickets',settled,'applied',p_apply);
end $function$
;
grant execute on function public.predictions_admin_economy(uuid,integer,numeric,boolean,text,text,integer) to postgres, service_role;

CREATE OR REPLACE FUNCTION public.predictions_casino_action(p_actor uuid, p_operation text, p_request uuid, p_stake integer DEFAULT NULL::integer, p_round uuid DEFAULT NULL::uuid, p_version integer DEFAULT NULL::integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare atime timestamptz:=clock_timestamp(); d date:=(atime at time zone 'Europe/Athens')::date; u public.predictions_casino_days%rowtype; r public.predictions_casino_rounds%rowtype; receipt public.predictions_casino_requests%rowtype;
 h jsonb; cards int[]; other int[]; idx int; wager int:=0; total int; dealer_total int; payout int:=0; initial boolean:=false; finish boolean:=false; sym int[]; natural boolean; split_aces boolean; n int; old_bet int; extra_game text; daily_limit integer; outcome int; choice int; multiplier int; vals int[];
begin
 perform pg_advisory_xact_lock(542602,1);
 select casino_daily_wager_limit into strict daily_limit from public.predictions_settings where singleton;
 if p_request is null or p_operation is null or p_operation not in ('slots','start','hit','stand','double','split','roulette_red','roulette_black','dice_low','dice_high','coin_heads','coin_tails','scratch','hilo_low','hilo_high','wheel') then raise exception 'Άκυρο αίτημα.';end if;
 if not exists(select 1 from public.predictions_accounts where id=p_actor and status='approved') then raise exception 'Δεν επιτρέπεται.';end if;
 select * into receipt from public.predictions_casino_requests where account_id=p_actor and request_id=p_request;
 if found then
  if receipt.operation is distinct from p_operation or receipt.stake is distinct from p_stake or receipt.round_id is distinct from p_round or receipt.version is distinct from p_version then raise exception 'Το αίτημα έχει ήδη χρησιμοποιηθεί.';end if;
  return public.predictions_casino_state(p_actor);
 end if;
 if not exists(select 1 from public.predictions_settings where singleton and economy_enabled) then raise exception 'Η οικονομία είναι κλειστή.';end if;
 perform public.predictions_weekly(atime);
 perform 1 from public.predictions_accounts where id=p_actor and status='approved' for update;
 if not found then raise exception 'Δεν επιτρέπεται.';end if;
 insert into public.predictions_casino_days(account_id,day) values(p_actor,d) on conflict do nothing;
 select * into u from public.predictions_casino_days where account_id=p_actor and day=d for update;
 extra_game:=case when p_operation in ('roulette_red','roulette_black','dice_low','dice_high','coin_heads','coin_tails','scratch','hilo_low','hilo_high','wheel') then split_part(p_operation,'_',1) else null end;
 if p_operation in ('slots','start') or extra_game is not null then
  if p_round is not null or p_version is not null or p_stake is null or p_stake<10 or p_stake>100 then raise exception 'Ποντάρισμα 10–100 μαρκών.';end if;
  if exists(select 1 from public.predictions_casino_rounds where account_id=p_actor and status='open') then raise exception 'Ολοκλήρωσε πρώτα την παρτίδα Blackjack.';end if;
  if (p_operation='slots' and u.slot_count>=20) or (p_operation='start' and u.blackjack_count>=10) or (extra_game is not null and u.extra_count>=20) then raise exception 'Το ημερήσιο όριο παιχνιδιών εξαντλήθηκε.';end if;
  wager:=p_stake;
  if u.wagered+wager>daily_limit or public.predictions_long_spendable(p_actor,d)<wager then raise exception 'Υπέρβαση ορίου ή ανεπαρκείς ελεύθερες μάρκες.';end if;
  if p_operation='slots' then
   select array_agg(1+get_byte(extensions.gen_random_bytes(1),0)%8 order by x) into sym from generate_series(1,3)x;
   -- Each reel has eight equally likely symbols. 8 divides 256 exactly.
   payout:=case when sym[1]=sym[2] and sym[2]=sym[3] then case when sym[1]=8 then 16*wager else 8*wager end when sym[1]=sym[2] or sym[1]=sym[3] or sym[2]=sym[3] then 2*wager else 0 end;
   insert into public.predictions_casino_rounds(account_id,day,kind,stake,paid,status,reels,settled_at) values(p_actor,d,'slots',wager,payout,'settled',sym,atime) returning * into r;
   update public.predictions_casino_days set slot_count=slot_count+1 where account_id=p_actor and day=d;
  elsif extra_game is not null then
   choice:=case when p_operation in ('roulette_red','dice_low','coin_heads','hilo_low') then 1 when p_operation in ('roulette_black','dice_high','coin_tails','hilo_high') then 2 else 0 end;
   if extra_game='roulette' then
    outcome:=public.predictions_casino_uniform(37);
    multiplier:=case when outcome=0 then 0 when (outcome=any(array[1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36]))=(choice=1) then 2 else 0 end;
    sym:=array[outcome,choice];
   elsif extra_game='dice' then
    vals:=array[1+public.predictions_casino_uniform(6),1+public.predictions_casino_uniform(6)];outcome:=vals[1]+vals[2];
    multiplier:=case when outcome=7 then 1 when (outcome<7)=(choice=1) then 2 else 0 end;
    sym:=array[vals[1],vals[2],choice];
   elsif extra_game='coin' then
    outcome:=1+public.predictions_casino_uniform(2);multiplier:=case when outcome=choice then 2 else 0 end;sym:=array[outcome,choice];
   elsif extra_game='scratch' then
    sym:=array[1+public.predictions_casino_uniform(4),1+public.predictions_casino_uniform(4),1+public.predictions_casino_uniform(4)];
    multiplier:=case when sym[1]=sym[2] and sym[2]=sym[3] then 6 when sym[1]=sym[2] or sym[1]=sym[3] or sym[2]=sym[3] then 1 else 0 end;
   elsif extra_game='hilo' then
    outcome:=1+public.predictions_casino_uniform(52);n:=(outcome-1)%13+1;
    multiplier:=case when n=7 then 1 when (n<7)=(choice=1) then 2 else 0 end;sym:=array[outcome,choice];
   elsif extra_game='wheel' then
    outcome:=1+public.predictions_casino_uniform(8);multiplier:=(array[0,0,0,1,1,1,2,3])[outcome];sym:=array[outcome,multiplier];
   end if;
   payout:=multiplier*wager;
   insert into public.predictions_casino_rounds(account_id,day,kind,stake,paid,status,reels,settled_at) values(p_actor,d,extra_game,wager,payout,'settled',sym,atime) returning * into r;
   update public.predictions_casino_days set extra_count=extra_count+1 where account_id=p_actor and day=d;
  else
   select array_agg(x order by gen_random_uuid()) into cards from generate_series(1,52)x;
   insert into public.predictions_casino_rounds(account_id,day,kind,stake,status,deck,dealer,hands) values(p_actor,d,'blackjack',wager,'open',cards[5:52],array[cards[2],cards[4]],jsonb_build_array(jsonb_build_object('cards',array[cards[1],cards[3]],'bet',wager,'done',false))) returning * into r;
   update public.predictions_casino_days set blackjack_count=blackjack_count+1 where account_id=p_actor and day=d;
   initial:=true;
   total:=public.predictions_casino_score(array[cards[1],cards[3]]);
   dealer_total:=public.predictions_casino_score(r.dealer);
   if total=21 or dealer_total=21 then
    payout:=case when total=21 and dealer_total=21 then wager when total=21 then (5*wager)/2 else 0 end;
    r.hands:=jsonb_set(r.hands,'{0,done}','true');finish:=true;
   end if;
  end if;
 else
  if p_stake is not null or p_round is null or p_version is null then raise exception 'Άκυρη κίνηση.';end if;
  select * into r from public.predictions_casino_rounds where id=p_round and account_id=p_actor and kind='blackjack' and status='open' for update;
  if not found or r.version<>p_version then raise exception 'Η παρτίδα έχει αλλάξει. Κάνε ανανέωση.';end if;
  idx:=r.active_hand; h:=r.hands->idx; cards:=public.predictions_casino_cards(h);old_bet:=(h->>'bet')::int;
  if (h->>'done')::boolean then raise exception 'Η κίνηση δεν επιτρέπεται.';end if;
  if p_operation in ('double','split') then
   if r.day<>d or cardinality(cards)<>2 then raise exception 'Δεν επιτρέπεται πρόσθετο ποντάρισμα.';end if;
   if p_operation='split' and (jsonb_array_length(r.hands)<>1 or (cards[1]-1)%13<>(cards[2]-1)%13) then raise exception 'Το Split απαιτεί δύο φύλλα ίδιας αξίας, μία φορά ανά παρτίδα.';end if;
   wager:=old_bet;
   if u.wagered+wager>daily_limit or public.predictions_long_spendable(p_actor,d)<wager then raise exception 'Υπέρβαση ορίου ή ανεπαρκείς ελεύθερες μάρκες.';end if;
   r.stake:=r.stake+wager;
  end if;
  if p_operation='split' then
   split_aces:=(cards[1]-1)%13=0;
   other:=array[cards[2],r.deck[2]];cards:=array[cards[1],r.deck[1]];r.deck:=r.deck[3:cardinality(r.deck)];
   r.hands:=jsonb_build_array(jsonb_build_object('cards',cards,'bet',old_bet,'done',split_aces or public.predictions_casino_score(cards)>=21),jsonb_build_object('cards',other,'bet',old_bet,'done',split_aces or public.predictions_casino_score(other)>=21));
  else
   if p_operation in ('hit','double') then cards:=array_append(cards,r.deck[1]);r.deck:=r.deck[2:cardinality(r.deck)];end if;
   h:=jsonb_build_object('cards',cards,'bet',old_bet+wager,'done',p_operation in ('stand','double') or public.predictions_casino_score(cards)>=21);
   r.hands:=jsonb_set(r.hands,array[idx::text],h);
  end if;
  idx:=0;while idx<jsonb_array_length(r.hands) and (r.hands->idx->>'done')::boolean loop idx:=idx+1;end loop;
  r.active_hand:=least(idx,jsonb_array_length(r.hands)-1);
  if idx=jsonb_array_length(r.hands) then
   finish:=true;
   while public.predictions_casino_score(r.dealer)<17 loop r.dealer:=array_append(r.dealer,r.deck[1]);r.deck:=r.deck[2:cardinality(r.deck)];end loop;
   dealer_total:=public.predictions_casino_score(r.dealer);
   for h in select value from jsonb_array_elements(r.hands) loop
    total:=public.predictions_casino_score(public.predictions_casino_cards(h));old_bet:=(h->>'bet')::int;
    payout:=payout+case when total>21 then 0 when dealer_total>21 or total>dealer_total then 2*old_bet when total=dealer_total then old_bet else 0 end;
   end loop;
  end if;
  r.version:=r.version+1;
 end if;
 if wager>0 then
  update public.predictions_casino_days set wagered=wagered+wager where account_id=p_actor and day=d;
  update public.predictions_accounts set chips=chips-wager where id=p_actor;
  insert into public.predictions_ledger(account_id,amount,reason,reference) values(p_actor,-wager,'casino_stake',p_request::text);
 end if;
 if finish then r.status:='settled';r.paid:=payout;r.settled_at:=atime;end if;
 if r.kind='blackjack' then
  update public.predictions_casino_rounds set stake=r.stake,paid=r.paid,status=r.status,version=r.version,deck=r.deck,dealer=r.dealer,hands=r.hands,active_hand=r.active_hand,settled_at=r.settled_at where id=r.id;
 end if;
 if r.status='settled' and r.paid>0 then
  update public.predictions_accounts set chips=chips+r.paid where id=p_actor;
  insert into public.predictions_ledger(account_id,amount,reason,reference) values(p_actor,r.paid,'casino_payout',r.id::text);
 end if;
 insert into public.predictions_casino_requests(account_id,request_id,operation,stake,round_id,version,result_id) values(p_actor,p_request,p_operation,p_stake,p_round,p_version,r.id);
 return public.predictions_casino_state(p_actor);
end $function$
;
