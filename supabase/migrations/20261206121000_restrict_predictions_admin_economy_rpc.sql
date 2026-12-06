revoke all on function public.predictions_admin_economy(uuid,integer,numeric,boolean,text,text,integer) from public, anon, authenticated;
grant execute on function public.predictions_admin_economy(uuid,integer,numeric,boolean,text,text,integer) to postgres, service_role;
