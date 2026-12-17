import discord
from discord.ext import commands
import datetime, io, time, json, threading, os, asyncio
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.environ.get("DISCORD_TOKEN"")
WEBHOOK = "https://discord.com/api/webhooks/1583091893703675948/AsvCYTchirNIb7zZkCLUwzTz_8xfREQ2Sm6E7tbOkabaMuvAlsGWKEIX5YuEyh0zpjyU"
GUILD_ID = 1553798592341217280
PORT = int(os.environ.get("PORT", 8080))
LOCAL_IP = "192.168.1.50"   # // VERIFY — твой Wi-Fi IP
SPAM_LIMIT = 5
SPAM_WINDOW = 60
BLOCK_MIN = 10

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

recent = {}

PAGE = r"""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Приказы</title><style>
body{font-family:Arial;background:#12151c;color:#eee;padding:16px;max-width:640px;margin:0 auto}
input,select,textarea{width:100%;padding:8px;margin-bottom:7px;border-radius:6px;border:1px solid #333;background:#252a33;color:#eee;font-size:13px}
button{width:100%;padding:10px;border:0;border-radius:6px;background:#5865f2;color:#fff;margin-bottom:8px;font-size:14px;cursor:pointer}
.wh{background:#2a6}#st{margin-top:10px;padding:10px;background:#1c2028;border-radius:6px;font-size:13px;white-space:pre-wrap}
</style></head><body>
<h1>Приказы — Армия РРП</h1>
<select id="t">
<option value="rank">Присвоение звания</option><option value="award">Награждение</option>
<option value="appoint">Назначение</option><option value="dismiss">Снятие</option>
<option value="leave">Отпуск</option><option value="punish">Взыскание</option>
<option value="spec">Спецзадание</option><option value="combat">Боевой приказ</option>
<option value="alert">Тревога</option></select>
<input id="fio" value="Иванов Иван Иванович">
<input id="rank" value="Майор">
<input id="pos" value="командир роты">
<input id="unit" value="00000">
<input id="extra" value="3 года 4 месяца">
<textarea id="basis">В соответствии с Федеральным законом от 28 марта 1998 г. № 53-ФЗ.</textarea>
<input id="date" value="15 июня 2025 г."><input id="num" value="447-К">
<input id="signRank" value="Генерал-полковник"><input id="signName" value="С.А. Сидоров">
<input id="city" value="г. Москва">
<button class="wh" onclick="send()">Отправить приказ в Discord</button>
<div id="st">Готово.</div>
<script>
const p = new URLSearchParams(location.search);
const USER = p.get('u') || localStorage.getItem('did') || '';
if (p.get('u')) localStorage.setItem('did', p.get('u'));
const TITLES = {rank:"о присвоении воинского звания",award:"о награждении",appoint:"о назначении на должность",
dismiss:"о снятии с должности",leave:"о предоставлении отпуска",punish:"о дисциплинарном взыскании",
spec:"о направлении на специальное задание",combat:"боевой приказ",alert:"об объявлении тревоги"};
function wrap(ctx, text, x, y, maxW, lh){
 const words=text.split(' '); let line='';
 for(const w of words){ const test=line+w+' ';
  if(ctx.measureText(test).width>maxW && line){ ctx.fillText(line,x,y); line=w+' '; y+=lh; } else line=test; }
 if(line) ctx.fillText(line,x,y); return y+lh;
}
async function drawOrder(){
 const d = {
  type:document.getElementById('t').value,
  fio:document.getElementById('fio').value, rank:document.getElementById('rank').value,
  pos:document.getElementById('pos').value, unit:document.getElementById('unit').value,
  extra:document.getElementById('extra').value, basis:document.getElementById('basis').value,
  date:document.getElementById('date').value, num:document.getElementById('num').value,
  signRank:document.getElementById('signRank').value, signName:document.getElementById('signName').value,
  city:document.getElementById('city').value
 };
 const w=620,h=1000, c=document.createElement('canvas');
 c.width=w*2; c.height=h*2; const ctx=c.getContext('2d'); ctx.scale(2,2);
 ctx.fillStyle='#fff'; ctx.fillRect(0,0,w,h);
 ctx.fillStyle='#111'; ctx.textAlign='center'; ctx.font='bold 12px Arial';
 ctx.fillText('МИНИСТЕРСТВО ОБОРОНЫ', w/2, 30);
 ctx.fillText('АРМИИ РРП', w/2, 46);
 ctx.font='11px Arial'; ctx.fillText('ГЕНЕРАЛЬНЫЙ ШТАБ ВООРУЖЁННЫХ СИЛ', w/2, 68);
 ctx.fillText('ВОЙСКОВАЯ ЧАСТЬ '+d.unit, w/2, 84);
 ctx.strokeStyle='#1a3a6b'; ctx.beginPath(); ctx.moveTo(30,105); ctx.lineTo(w-30,105); ctx.stroke();
 ctx.fillStyle='#111'; ctx.font='bold 22px Arial'; ctx.fillText('ПРИКАЗ', w/2, 140);
 ctx.font='bold 13px Arial'; ctx.fillText(TITLES[d.type]||'', w/2, 162);
 ctx.font='12px Arial'; ctx.textAlign='left'; ctx.fillText(d.city, 40, 190);
 ctx.textAlign='right'; ctx.fillText('«'+d.date+'»', w-40, 190); ctx.fillText('№ '+d.num, w-40, 206);
 ctx.textAlign='left'; ctx.font='13px Arial'; let y=236;
 d.basis.split('\n').forEach(l=>{ y=wrap(ctx,l,40,y,w-80,18); });
 y+=10; ctx.textAlign='center'; ctx.font='bold 14px Arial'; ctx.fillText('ПРИКАЗЫВАЮ:', w/2, y); y+=26;
 ctx.textAlign='left'; ctx.font='13px Arial';
 y=wrap(ctx,'1. '+buildPoint(d.type,d),40,y,w-80,18);
 y=wrap(ctx,'2. Начальнику штаба — заместителю командира войсковой части '+d.unit+' обеспечить внесение соответствующих изменений в личное дело военнослужащего, воинские документы и учётные данные.',40,y,w-80,18);
 y=wrap(ctx,'3. Настоящий приказ довести до сведения личного состава части, касающейся, и довести до командира (начальника) в установленные сроки.',40,y,w-80,18);
 y=wrap(ctx,'4. Контроль за исполнением настоящего приказа возложить на заместителя командира войсковой части '+d.unit+'.',40,y,w-80,18);
 y+=24; ctx.fillText(d.signRank,40,y); ctx.fillText('Войсковая часть '+d.unit,40,y+18);
 ctx.textAlign='center'; ctx.fillText('___________', w-160, y); ctx.fillText(d.signName, w-160, y+18);
 ctx.save(); ctx.translate(w-80,y+70); ctx.rotate(-0.2); ctx.strokeStyle='#2a4f8a'; ctx.lineWidth=3;
 ctx.beginPath(); ctx.arc(0,0,42,0,Math.PI*2); ctx.stroke(); ctx.fillStyle='#2a4f8a'; ctx.font='bold 9px Arial'; ctx.textAlign='center';
 ctx.fillText('АРМИЯ РРП',0,-4); ctx.fillText('★',0,14); ctx.restore();
 ctx.textAlign='left'; ctx.fillStyle='#555'; ctx.font='10px Arial';
 ctx.fillText('Экз. № 1 — в дело',40,h-40); ctx.fillText('Экз. № 2 — командиру войсковой части '+d.unit,40,h-26);
 ctx.textAlign='center'; ctx.fillStyle='#333'; ctx.font='11px Arial';
 ctx.fillText('СЛУЖИМ РОССИИ — ЧЕСТЬ И ДОБЛЕСТЬ', w/2, h-10);
 return c;
}
function buildPoint(t,d){ const e=d.extra,f=d.fio,r=d.rank,p=d.pos,u=d.unit;
 return ({rank:`ПРИСВОИТЬ воинское звание «${r}» ${f}, ${p} в/ч ${u}, срок службы ${e}.`,
 award:`НАГРАДИТЬ ${f}, ${r}, ${p} в/ч ${u}, наградой «${e}».`,
 appoint:`НАЗНАЧИТЬ ${f}, ${r}, на должность ${e} в/ч ${u}.`,
 dismiss:`ОСВОБОДИТЬ ${f}, ${r}, от должности ${p} в/ч ${u} в связи с ${e}.`,
 leave:`ПРЕДОСТАВИТЬ отпуск ${f}, ${r}, ${p} в/ч ${u}, сроком ${e}.`,
 punish:`За нарушение дисциплины (${e}) ОБЪЯВИТЬ взыскание ${f}, ${r}, ${p} в/ч ${u}.`,
 spec:`НАПРАВИТЬ ${f}, ${r}, ${p} в/ч ${u}, на спецзадание: ${e}.`,
 combat:`ПРИКАЗЫВАЮ в/ч ${u} перейти в боевую готовность «Полная». Задача: ${e}.`,
 alert:`ОБЪЯВИТЬ тревогу в/ч ${u}. Причина: ${e}.`})[t]||e; }
async function send(){
 const st=document.getElementById('st');
 let uid=USER || prompt('Твой Discord ID:');
 if(!uid){st.textContent='Нужен ID';return;}
 st.textContent='Готовлю фото...';
 const c=await drawOrder();
 c.toBlob(async blob=>{
  const reader=new FileReader();
  reader.onload=async()=>{
   st.textContent='Отправляю...';
   try{
    const r=await fetch('/order',{method:'POST',headers:{'Content-Type':'application/json'},
     body:JSON.stringify({user_id:uid,png:reader.result})});
    const d=await r.json();
    st.textContent=d.ok?'Отправлено.':('Ошибка: '+d.error);
   }catch(e){st.textContent='Нет связи: '+e.message;}
  };
  reader.readAsDataURL(blob);
 },'image/png');
}
</script></body></html>"""

class SpamView(discord.ui.View):
    def __init__(self, offender):
        super().__init__(timeout=600)
        self.offender = offender

    @discord.ui.button(label="Замутить 10 мин", style=discord.ButtonStyle.danger)
    async def mute(self, i, b):
        try:
            await self.offender.timeout(datetime.timedelta(minutes=BLOCK_MIN), reason="Спам")
            await i.response.send_message(f"🔇 {self.offender.mention} замучен.", ephemeral=True)
        except Exception as e:
            await i.response.send_message(f"Ошибка: {e}", ephemeral=True)

    @discord.ui.button(label="Забанить", style=discord.ButtonStyle.danger)
    async def ban(self, i, b):
        try:
            await self.offender.ban(reason="Спам")
            await i.response.send_message(f"🔨 {self.offender} забанен.", ephemeral=True)
        except Exception as e:
            await i.response.send_message(f"Ошибка: {e}", ephemeral=True)

    @discord.ui.button(label="Игнор", style=discord.ButtonStyle.secondary)
    async def ign(self, i, b):
        await i.response.send_message("Ок.", ephemeral=True); self.stop()

class H(BaseHTTPRequestHandler):
    def _send(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.encode("utf-8"))

    def do_POST(self):
        if self.path != "/order":
            self._send(404, json.dumps({"ok": False, "error": "not found"})); return
        try:
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}")
            import base64
            png = base64.b64decode(d.get("png", "").split(",")[-1])
            uid = int(d.get("user_id", 0))
        except Exception as e:
            self._send(400, json.dumps({"ok": False, "error": str(e)})); return

        async def run():
            import aiohttp
            data = aiohttp.FormData()
            data.add_field("file", io.BytesIO(png), filename="prikaz.png", content_type="image/png")
            payload = {"username": "Командование Армии РРП"}
            if uid: payload["content"] = f"Приказ от <@{uid}>"
            data.add_field("payload_json", json.dumps(payload))
            async with aiohttp.ClientSession() as s:
                async with s.post(WEBHOOK, data=data) as r:
                    if r.status != 200:
                        return {"ok": False, "error": f"webhook {r.status}"}
            if uid:
                guild = bot.get_guild(GUILD_ID)
                member = guild.get_member(uid) if guild else None
                now = time.time()
                recent.setdefault(uid, [])
                recent[uid] = [t for t in recent[uid] if now - t < SPAM_WINDOW]
                recent[uid].append(now)
                if len(recent[uid]) >= SPAM_LIMIT and member:
                    recent[uid].clear()
                    emb = discord.Embed(title="⚠️ Спам приказами",
                        description=f"{member.mention} (`{member.id}`) — {SPAM_LIMIT} за {SPAM_WINDOW}с",
                        color=0xff4444)
                    owner = member.guild.owner
                    if owner:
                        try: await owner.send(embed=emb, view=SpamView(member))
                        except: pass
            return {"ok": True}

        fut = asyncio.run_coroutine_threadsafe(run(), bot.loop)
        try:
            self._send(200, json.dumps(fut.result(25), ensure_ascii=False))
        except Exception as e:
            self._send(500, json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False))

    def log_message(self, fmt, *args): pass

@bot.tree.command(name="панель", description="Открыть панель приказов")
async def panel_cmd(i: discord.Interaction):
    url = f"http://{LOCAL_IP}:{PORT}/?u={i.user.id}"
    embed = discord.Embed(title="📜 Приказы Армии РРП",
        description="Нажми кнопку. Панель откроется в той же Wi-Fi сети.", color=0x5865f2)
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="Открыть приказы", url=url, style=discord.ButtonStyle.link))
    await i.response.send_message(embed=embed, view=view, ephemeral=True)

@bot.tree.command(name="мойid", description="Показать твой Discord ID")
async def myid_cmd(i: discord.Interaction):
    await i.response.send_message(f"Твой ID: `{i.user.id}`", ephemeral=True)

@bot.event
async def on_ready():
    await bot.tree.sync()
    g = bot.get_guild(GUILD_ID)
    print(f"Бот {bot.user} готов | Сервер: {g.name if g else 'НЕ НАЙДЕН'}")

if __name__ == "__main__":
    threading.Thread(target=lambda: bot.run(TOKEN), daemon=True).start()
    print(f"Сервер на http://{LOCAL_IP}:{PORT} — открой в Chrome")
    HTTPServer(("0.0.0.0", PORT), H).serve_forever()