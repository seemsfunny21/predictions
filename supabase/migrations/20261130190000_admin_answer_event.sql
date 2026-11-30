CREATE OR REPLACE FUNCTION public.predictions_admin_answer_event(
 p_actor uuid,
 p_event uuid,
 p_side text
)
RETURNS jsonb
LANGUAGE plpgsql
SET search_path TO ''
AS $function$
DECLARE
 v_local timestamp := clock_timestamp() at time zone 'Europe/Athens';
 v_target_date date;
 v_options jsonb;
 v_at timestamptz := clock_timestamp();
BEGIN
 PERFORM pg_advisory_xact_lock(542602,1);

 IF NOT EXISTS (
  SELECT 1 FROM public.predictions_accounts
  WHERE id=p_actor AND is_admin AND status='approved'
 ) THEN
  RAISE EXCEPTION 'Δεν επιτρέπεται.';
 END IF;

 SELECT r.target_date,e.options
 INTO v_target_date,v_options
 FROM public.predictions_events e
 JOIN public.predictions_rounds r USING(open_date)
 WHERE e.id=p_event AND e.settled_at IS NULL
 FOR UPDATE OF e;

 IF NOT FOUND THEN
  RAISE EXCEPTION 'Η ερώτηση έχει ήδη απαντηθεί ή δεν υπάρχει.';
 END IF;

 IF v_target_date>v_local::date
    OR (v_target_date=v_local::date AND v_local::time<time '17:00') THEN
  RAISE EXCEPTION 'Η καταχώριση πραγματικού αποτελέσματος επιτρέπεται από τις 17:00.';
 END IF;

 IF p_side IS NULL OR NOT EXISTS (
  SELECT 1 FROM jsonb_array_elements(v_options) opt
  WHERE opt->>'key'=p_side
 ) THEN
  RAISE EXCEPTION 'Μη έγκυρη απάντηση.';
 END IF;

 UPDATE public.predictions_events
 SET result=p_side,settled_at=v_at
 WHERE id=p_event AND settled_at IS NULL;

 PERFORM public.predictions_finish_ready(v_at);

 RETURN jsonb_build_object(
  'ok',true,
  'event_id',p_event,
  'result',p_side,
  'settled_at',v_at
 );
END
$function$;

REVOKE ALL ON FUNCTION public.predictions_admin_answer_event(uuid,uuid,text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.predictions_admin_answer_event(uuid,uuid,text) TO service_role;