const assert=require("node:assert/strict"),fs=require("node:fs");
const app=fs.readFileSync("app.js","utf8"),fn=fs.readFileSync("supabase/functions/predictions-account/index.ts","utf8");
assert.ok(!app.includes("login_profiles"),"client must not fetch member list before login");
assert.ok(!fn.includes("login_profiles"),"server action removed");
assert.ok(!app.includes("loginAvatar"),"no pre-login member photos");
assert.ok(app.includes('localStorage.removeItem("predictions-login-photo-index-v1")'),"old cached login photo index cleared");
assert.ok(app.includes("renderPin(null)"),"manual nickname login shown");
console.log("login-profiles-closed ok");
