import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.57.4";
import * as webpush from "jsr:@negrel/webpush@0.5.0";

const BASE=Deno.env.get("SUPABASE_URL")||"";
const KEY=Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")||"";
if(!BASE||!KEY)throw new Error("Missing Supabase config");
const db=createClient(BASE,KEY,{auth:{persistSession:false,autoRefreshToken:false}});
const APP="https://seemsfunny21.github.io";
const LINK=APP+"/predictions/";
const FCM_URL=BASE.replace(/\/$/,"")+"/functions/v1/voltes-fcm";
const HEAD={"Access-Control-Allow-Origin":APP,"Access-Control-Allow-Methods":"GET,POST,OPTIONS",
  "Access-Control-Allow-Headers":"Content-Type,X-Predictions-Session,X-Predictions-Dispatch-Secret",
  "Cache-Control":"no-store","Vary":"Origin"};
const json=(obj:unknown,status=200)=>new Response(JSON.stringify(obj),{
  status,headers:{...HEAD,"Content-Type":"application/json; charset=utf-8"}});
const fail=(error:string,status=400)=>json({ok:false,error},status);
const uuid=/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/i;
const b64=/^[A-Za-z0-9_-]+$/;
const hex64=/^[a-f0-9]{64}$/;
const encoder=new TextEncoder();
async function digest(x:string){const b=new Uint8Array(await crypto.subtle.digest("SHA-256",encoder.encode(x)));
 return [...b].map(a=>a.toString(16).padStart(2,"0")).join("");}
async function secret(name:string){
 const {data,error}=await db.from("reminder_push_secrets").select("value").eq("name",name).single();
 if(error||!data?.value)throw error||new Error("No server push key");
 return data.value as Record<string,unknown>;
}
let pushServer:Promise<webpush.ApplicationServer>|undefined;
function server(){return pushServer ||= (async()=>{
 const v=await secret("vapid");
 const keys=await webpush.importVapidKeys(v.exported as webpush.ExportedVapidKeys);
 return webpush.ApplicationServer.new({contactInformation:LINK,vapidKeys:keys});
})().catch(e=>{pushServer=undefined;throw e;});}
function validEndpoint(endpoint:unknown):endpoint is string{
 if(typeof endpoint!=="string"||endpoint.length>1600)return false;
 try{
  const u=new URL(endpoint),h=u.hostname.toLowerCase();
  return u.protocol==="https:"&&!u.username&&!u.password&&(
    h==="fcm.googleapis.com"||h.endsWith(".push.apple.com")||h.endsWith(".push.services.mozilla.com")||h==="updates.push.services.mozilla.com"||h==="wns2-par02p.notify.windows.com"||h.endsWith(".notify.windows.com")
  );
 }catch{return false;}
}
function subscriptionFrom(body:Record<string,unknown>){
 const obj=body.subscription as Record<string,unknown>|undefined;
 const keys=obj?.keys as Record<string,unknown>|undefined;
 if(!validEndpoint(obj?.endpoint)||typeof keys?.p256dh!=="string"||
    keys.p256dh.length<60||keys.p256dh.length>150||!b64.test(keys.p256dh)||
    typeof keys.auth!=="string"||keys.auth.length<10||keys.auth.length>100||!b64.test(keys.auth))
  throw new Error("Invalid push subscription");
 return {endpoint:obj.endpoint,p256dh:keys.p256dh,auth:keys.auth};
}

const fields="id,account_id,session_hash,endpoint,p256dh,auth,enabled,last_test_at";
type Device={id:string,endpoint:string,p256dh:string,auth:string,account_id?:string,session_hash?:string,enabled?:boolean,last_test_at?:string|null};
function pushWindow(at=new Date(),kind=""){ 
 const parts=new Intl.DateTimeFormat("en-GB",{timeZone:"Europe/Athens",hour:"2-digit",minute:"2-digit",second:"2-digit",hourCycle:"h23"}).formatToParts(at);
 const p=(t:string)=>Number(parts.find(x=>x.type===t)?.value);
 const seconds=p("hour")*3600+p("minute")*60+p("second");
 if(kind==="reminder")return seconds>=72000&&seconds<72060?Math.max(1,72060-seconds):0;
 return seconds>=36000&&seconds<79200?Math.max(1,Math.min(600,79200-seconds)):0;
}
async function send(d:Device,payload:Record<string,unknown>,kind=""){
 if(!pushWindow(new Date(),kind))throw new Error("Quiet hours");
 const app=await server();
 const ttl=pushWindow(new Date(),kind);if(!ttl)throw new Error("Quiet hours");
 await app.subscribe({endpoint:d.endpoint,keys:{p256dh:d.p256dh,auth:d.auth}}).pushTextMessage(JSON.stringify(payload),{ttl,urgency:webpush.Urgency.Normal});
}
function statusCode(e:unknown){const x=e as {response?:{status?:number},status?:number};return Number(x?.response?.status||x?.status||0);}
const messages:Record<string,string>={
 vote_morning:"Επιβεβαίωσε την προσέλευση του εργαζομένου.",vote_noon:"Επιβεβαίωσε τα αποτελέσματα των 13:00.",vote_final:"Μετά τη λήξη εργασίας, επιβεβαίωσε αν φώναξε προϊστάμενος.",
 round:"Άνοιξε ο νέος γύρος προβλέψεων.",event:"Προστέθηκε νέο γεγονός.",reminder:"Δεν έχεις υποβάλει δελτίο. Οι προβλέψεις παραμένουν διαθέσιμες έως τα μεσάνυχτα.",
 registration:"Υπάρχει νέο αίτημα εγγραφής.",approved:"Ο λογαριασμός σου εγκρίθηκε.",
 loan_request:"Υπάρχει νέο αίτημα στην Τράπεζα.",loan_accepted:"Το αίτημά σου στην Τράπεζα έγινε δεκτό.",
 loan_repaid:"Υπάρχει νέα ενημέρωση στην Τράπεζα.",gift:"Έλαβες ένα ιδιωτικό δώρο.",settled:"Ένα δελτίο σου εκκαθαρίστηκε.",won:"Κέρδισες σε δελτίο! Δες το αποτέλεσμα.",chat:"Υπάρχουν νέα μηνύματα στο κοινό chat.",private_chat:"Έχεις νέα προσωπικά μηνύματα.",draw:"Ολοκληρώθηκε η ημερήσια κλήρωση.",bot_chat:"Ο Κουβάς έχει κάτι να πει στο κοινό chat."
};
const target:Record<string,string>={registration:"admin",approved:"events",loan_request:"bank",loan_accepted:"bank",loan_repaid:"bank",gift:"profile",settled:"tickets",won:"tickets",chat:"chat",private_chat:"chat",draw:"events",bot_chat:"chat"};
const preferenceKinds=["round","event","reminder","registration","approved","loan_request","loan_accepted","loan_repaid","gift","settled","vote_morning","vote_noon","vote_final","won","chat","private_chat","draw","bot_chat"];
async function readPreferences(id:string){const {data,error}=await db.from("predictions_push_preferences").select("disabled").eq("account_id",id).maybeSingle();if(error)throw error;return (data?.disabled||["bot_chat"]) as string[];}
async function dispatchNativeFcm(dispatchSecret:string){
 const now=new Date(), nowIso=now.toISOString(), stale=new Date(now.getTime()-5*60*1000).toISOString();
 const {data:pending,error}=await db.from("predictions_push_queue")
  .select("id,account_id,kind,round_day,expires_at,fcm_attempts")
  .gt("expires_at",nowIso).is("fcm_sent_at",null)
  .or("fcm_claimed_at.is.null,fcm_claimed_at.lt."+stale)
  .order("created_at",{ascending:true}).limit(50);
 if(error)throw error;
 let claimed=0,sent=0,failed=0;
 for(const q of pending||[]){
  if(!pushWindow(new Date(),q.kind))continue;
  const disabled=await readPreferences(q.account_id);
  if(disabled.includes(q.kind)){
   const {error:skipError}=await db.from("predictions_push_queue").update({fcm_sent_at:nowIso,fcm_claimed_at:null}).eq("id",q.id).is("fcm_sent_at",null);
   if(skipError)throw skipError;
   continue;
  }
  if(q.kind==="reminder"){
   const {count,error:ticketError}=await db.from("predictions_tickets").select("id",{count:"exact",head:true}).eq("account_id",q.account_id).eq("open_date",q.round_day);
   if(ticketError)throw ticketError;
   if(count){
    const {error:skipError}=await db.from("predictions_push_queue").update({fcm_sent_at:nowIso,fcm_claimed_at:null}).eq("id",q.id).is("fcm_sent_at",null);
    if(skipError)throw skipError;
    continue;
   }
  }
  const {data:claim,error:claimError}=await db.from("predictions_push_queue")
   .update({fcm_claimed_at:nowIso,fcm_attempts:(q.fcm_attempts||0)+1})
   .eq("id",q.id).is("fcm_sent_at",null)
   .or("fcm_claimed_at.is.null,fcm_claimed_at.lt."+stale).select("id").maybeSingle();
  if(claimError)throw claimError;
  if(!claim)continue;
  claimed++;
  try{
   const response=await fetch(FCM_URL,{
    method:"POST",
    headers:{"Content-Type":"application/json","x-predictions-dispatch-secret":dispatchSecret},
    body:JSON.stringify({action:"sendPredictions",accountId:q.account_id,title:"Τι θα συμβεί αύριο στη δουλειά;",body:messages[q.kind]||"Έχεις νέα ενημέρωση.",kind:q.kind})
   });
   const result=await response.json();
   if(!response.ok||!result?.ok)throw new Error("Native FCM dispatch failed ("+response.status+")");
   if(Number(result.failed||0)>0&&Number(result.sent||0)===0)throw new Error("No native FCM device accepted the notification.");
   const {error:markError}=await db.from("predictions_push_queue").update({fcm_sent_at:new Date().toISOString(),fcm_claimed_at:null}).eq("id",q.id);
   if(markError)throw markError;
   sent+=Number(result.sent||0);failed+=Number(result.failed||0);
  }catch(error){
   const attempts=(q.fcm_attempts||0)+1;
   const patch=attempts>=5?{fcm_sent_at:new Date().toISOString(),fcm_claimed_at:null}:{fcm_claimed_at:null};
   const {error:retryError}=await db.from("predictions_push_queue").update(patch).eq("id",q.id);
   if(retryError)throw retryError;
   failed++;
   console.error("Native FCM queue item",q.id,String(error));
  }
 }
 return {claimed,sent,failed};
}

async function dispatch(dispatchSecret:string){
 if(!pushWindow()&&!pushWindow(new Date(),"reminder"))return json({ok:true,quiet:true,claimed:0,sent:0,failed:0});
 const {data:rows,error}=await db.rpc("predictions_push_claim",{p_limit:50});if(error)throw error;
 let sent=0,failed=0;
 for(let i=0;i<(rows||[]).length;i+=5)await Promise.all((rows||[]).slice(i,i+5).map(async (r:any)=>{
  const {data:d,error:de}=await db.from("predictions_push_devices").select(fields).eq("id",r.device_id).maybeSingle();
  const {data:q,error:qe}=await db.from("predictions_push_queue").select("account_id,expires_at,kind,round_day").eq("id",r.queue_id).maybeSingle();
  if(de||qe)throw de||qe;
  let valid=!!(d&&q&&d.enabled&&d.account_id===q.account_id&&Date.parse(q.expires_at)>Date.now());
  if(valid){const {data:ss,error:se}=await db.from("predictions_sessions").select("account_id").eq("token_hash",d!.session_hash).eq("account_id",d!.account_id).gt("expires_at",new Date().toISOString()).maybeSingle();if(se)throw se;valid=!!ss;}
  if(valid){const {data:a,error:ae}=await db.from("predictions_accounts").select("status").eq("id",d!.account_id).single();if(ae)throw ae;valid=a.status==="approved";}
  if(valid){valid=!(await readPreferences(q!.account_id)).includes(q!.kind);}
  if(valid&&q!.kind==="reminder"){const {count,error:te}=await db.from("predictions_tickets").select("id",{count:"exact",head:true}).eq("account_id",q!.account_id).eq("open_date",q!.round_day);if(te)throw te;valid=!count;}
  let patch:Record<string,unknown>={};
  if(!valid)patch={stopped_at:new Date().toISOString()};
  else if(!pushWindow(new Date(),r.kind))return;
  else try{
   await send(d as Device,{title:"Τι θα συμβεί αύριο στη δουλειά;",body:messages[r.kind]||"Έχεις νέα ενημέρωση.",tag:"predictions-"+r.queue_id,url:LINK+"?open="+(target[r.kind]||"events")},r.kind);
   patch={sent_at:new Date().toISOString()};sent++;
  }catch(e){failed++;const status=statusCode(e);if([404,410].includes(status))await db.from("predictions_push_devices").update({enabled:false}).eq("id",r.device_id).eq("session_hash",d!.session_hash);if([404,410].includes(status)||r.attempts>=4)patch={stopped_at:new Date().toISOString()};}
  if(Object.keys(patch).length){const {error:ue}=await db.from("predictions_push_deliveries").update(patch).eq("queue_id",r.queue_id).eq("device_id",r.device_id);if(ue)throw ue;}
 }));
 let nativeFcm={claimed:0,sent:0,failed:0};
 try{nativeFcm=await dispatchNativeFcm(dispatchSecret);}catch(error){nativeFcm.failed++;console.error("Native FCM batch",String(error));}
 return json({ok:true,claimed:rows?.length||0,sent,failed,nativeFcm});
}
Deno.serve(async(req:Request)=>{
 if(req.method==="OPTIONS")return new Response(null,{status:204,headers:HEAD});
 if(req.method!=="POST")return fail("Method not allowed",405);
 try{
 const raw=await req.text();if(raw.length>12000)return fail("Request too large",413);const b=JSON.parse(raw);
 if(b.action==="dispatch"){
  const h=req.headers.get("x-predictions-dispatch-secret")||"";
  if(!hex64.test(h))return fail("Forbidden",403);
  const {data,error}=await db.rpc("predictions_cron_authorized",{p_secret:h});if(error||!data)return fail("Forbidden",403);
  return await dispatch(h);
 }
 const t=req.headers.get("x-predictions-session")||"";if(!hex64.test(t))return fail("Χρειάζεται σύνδεση.",401);const hash=await digest(t);
 const {data:ss,error:se}=await db.from("predictions_sessions").select("account_id").eq("token_hash",hash).gt("expires_at",new Date().toISOString()).maybeSingle();if(se)throw se;if(!ss)return fail("Η σύνδεση έληξε.",401);
 const id=ss.account_id;const {data:a,error:ae}=await db.from("predictions_accounts").select("status").eq("id",id).single();if(ae)throw ae;if(!["pending","approved"].includes(a.status))return fail("Μη ενεργός λογαριασμός.",403);
 if(b.action==="preferences"||b.action==="set_preferences"){
  if(a.status!=="approved")return fail("Χρειάζεται εγκεκριμένος λογαριασμός.",403);
  if(b.action==="set_preferences"){
   if(!Array.isArray(b.disabled)||b.disabled.length>preferenceKinds.length||b.disabled.some((k:unknown)=>typeof k!=="string"||!preferenceKinds.includes(k)))return fail("Μη έγκυρες επιλογές.");
   const disabled=[...new Set<string>(b.disabled)];
   const {error}=await db.from("predictions_push_preferences").upsert({account_id:id,disabled},{onConflict:"account_id"});if(error)throw error;
  }
  return json({ok:true,disabled:await readPreferences(id)});
 }
 if(b.action==="key"){const v=await secret("vapid");return json({ok:true,publicKey:v.publicKey});}
 if(b.action==="subscribe"){const sub=subscriptionFrom(b);const {error}=await db.rpc("predictions_push_subscribe",{a:id,h:hash,ep:sub.endpoint,pk:sub.p256dh,ak:sub.auth});if(error)throw error;return json({ok:true,enabled:true});}
 if(!validEndpoint(b.endpoint))return fail("Άκυρη συνδρομή.");
 const {data:d,error:de}=await db.from("predictions_push_devices").select(fields).eq("account_id",id).eq("endpoint",b.endpoint).eq("session_hash",hash).maybeSingle();if(de)throw de;
 if(b.action==="status")return json({ok:true,enabled:!!d?.enabled});
 if(b.action==="disable"){if(d){const {error}=await db.from("predictions_push_devices").update({enabled:false}).eq("id",d.id).eq("session_hash",hash);if(error)throw error;}return json({ok:true,enabled:false});}
 if(b.action==="test"){if(!pushWindow())return fail("Ώρες ησυχίας 22:00–10:00. Δοκίμασε μετά τις 10:00.",409);if(!d?.enabled)return fail("Ενεργοποίησε πρώτα τις ειδοποιήσεις.",409);const {data:upd,error}=await db.from("predictions_push_devices").update({last_test_at:new Date().toISOString()}).eq("id",d.id).eq("session_hash",hash).or("last_test_at.is.null,last_test_at.lt."+new Date(Date.now()-60000).toISOString()).select("id");if(error)throw error;if(!upd?.length)return fail("Περίμενε ένα λεπτό.",429);try{await send(d as Device,{title:"Τι θα συμβεί αύριο στη δουλειά;",body:"Δοκιμαστική ειδοποίηση.",tag:"predictions-test",url:LINK});}catch(e){if([404,410].includes(statusCode(e)))await db.from("predictions_push_devices").update({enabled:false}).eq("id",d.id).eq("session_hash",hash);throw e;}return json({ok:true,sent:true});}
 return fail("Άγνωστη ενέργεια.",400);
 }catch(e){console.error("predictions push",e instanceof Error?e.name:"failure");return fail("Πρόβλημα στις ειδοποιήσεις.",500);}
});
