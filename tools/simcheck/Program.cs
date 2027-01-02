// 유니티 없이 전투 규칙을 돌려 보는 시험. 쓰는 법: dotnet run -c Release --project tools/simcheck
// 규칙 시험을 먼저 하고, 봇이 캐릭터 6종으로 1~4스테이지를 깨는 결과를 표로 보여 준다.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using JMGG.Core;

static class Program
{
    static int failed;
    static void Check(bool ok, string what) { if (!ok) { failed++; Console.WriteLine("실패: " + what); } }
    static void Run(Match m, float seconds) { for (float t = 0; t < seconds; t += Match.Step) m.Tick(); }

    static int Main(string[] args)
    {
        string dir = AppContext.BaseDirectory; while (!Directory.Exists(Path.Combine(dir, "game/Assets/JMGG"))) dir = Path.GetDirectoryName(dir);
        var spec = new Spec(File.ReadAllText(Path.Combine(dir, "game/Assets/JMGG/Resources/JMGG/spec.json")));
        RuleTests(spec);
        Console.WriteLine(failed == 0 ? "규칙 시험 통과" : failed + "개 실패");
        int seeds = args.Length > 0 ? int.Parse(args[0]) : 5; if (args.Length > 1) Bot.HuntFix = int.Parse(args[1]); if (args.Length > 2) Bot.CountFix = int.Parse(args[2]); // 세 번째 값은 마리 수. 두 번째 값을 주면 그 사냥 스테이지에만 머문다
        foreach (var diff in new[] { "쉬움", "보통" })
        {
            Console.WriteLine("\n[" + diff + ", 혼자, 봇]  판마다 스테이지 끝의 시간과 거점, 마지막은 평균");
            for (int c = 0; c < spec.chars.Count; c++)
            {
                int wins = 0; float silver = 0, deaths = 0, core = 0, bossT = 0, kills = 0, lv = 0; string sample = "";
                for (int s = 0; s < seeds; s++)
                {
                    var m = new Match(spec, diff, new[] { c }, 100 + s); var bot = new Bot(m, m.players[0], s); float bossStart = 0;
                    while (m.phase != Phase.Victory && m.phase != Phase.Defeat && m.now < 1500) { bot.Think(); m.Tick(); if (m.stage == 4 && m.phase == Phase.Fight && bossStart == 0) { bossStart = m.now; lv += m.players[0].level; kills += m.players[0].kills; } }
                    if (m.phase == Phase.Victory) { wins++; } bossT += m.now - bossStart; silver += m.players[0].silverEarned; deaths += m.players[0].deaths; core += Math.Max(0, m.core.hp / m.core.maxHp); if (s == 0) sample = string.Join(" | ", m.log);
                }
                Console.WriteLine($"{spec.chars[c].name,-6} 클리어 {wins}/{seeds}, 보스 {bossT / seeds:0}초, 보스 앞 레벨 {lv / seeds:0.0}, 실버 {silver / seeds:0}, 쓰러짐 {deaths / seeds:0.0}, 거점 {100 * core / seeds:0}%  ({sample})");
            }
            Console.WriteLine("고른 사냥 스테이지 비율: " + string.Join(" ", Bot.used.Take(spec.hunt.Count).Select(x => x * 100 / Math.Max(1, Bot.used.Sum()) + "%"))); Console.WriteLine("고른 마리 수 비율: " + string.Join(" ", Bot.count.Select(x => x * 100 / Math.Max(1, Bot.count.Sum()) + "%"))); Array.Clear(Bot.used, 0, 20); Array.Clear(Bot.count, 0, 4);
        }
        return failed == 0 ? 0 : 1;
    }

    static Match Arena(Spec spec, int c, params int[] more)
    {
        var m = new Match(spec, "보통", new[] { c }.Concat(more), 1); foreach (var p in m.players) for (int i = 0; i < 5; i++) p.unlocked[i] = true;
        m.CheatSkipPhase(); m.Tick(); foreach (var p in m.players) m.CheatWarp(p); m.enemies.Clear(); m.Tick(); return m;
    }

    static void RuleTests(Spec spec)
    {
        Check(Math.Abs(spec.Curve(4, "hp_mult") - 2.197f) < .01f && Math.Abs(spec.Curve(5, "hp_mult") - 3.955f) < .01f, "스테이지 체력 배수");
        Check(spec.PrepSeconds(1) == 90 && spec.PrepSeconds(4) == 120 && spec.LimitSeconds(4) == 180, "정비 시간과 제한시간");

        // 구매
        var b = new Match(spec, "쉬움", new[] { 0 }, 1); var bp = b.players[0];
        Check(!b.Buy(bp, Slot.Weapon) && bp.tier[0] == 1, "실버 없이 못 삼"); b.CheatSilver(bp, 1000); float atk = b.AttackPower(bp);
        Check(b.Buy(bp, Slot.Weapon) && Math.Abs(b.AttackPower(bp) / atk - 2.1f) < .01f && Math.Abs(bp.silver - 940) < .1f, "2등급 무기"); Check(!b.Buy(bp, Slot.Weapon), "3등급은 첫 보스 뒤"); b.CheatWarp(bp); Check(!b.Buy(bp, Slot.Hat), "신전에서는 못 삼"); b.CheatWarp(bp);
        float hp = bp.maxHp; b.Buy(bp, Slot.Hat); Check(Math.Abs(bp.maxHp / hp - 1.3f) < .01f && Math.Abs(bp.hp - bp.maxHp) < 1, "2등급 모자");
        Check(b.Unlock(bp, 1) && bp.unlocked[1] && !b.Unlock(bp, 1), "스킬 해금"); Check(b.enemies.All(e => e.zoneOwner == bp), "정비 시간에는 본인 구역 몬스터만");

        // 본인 구역: 사냥 스테이지, 마리 수, 고정된 자리, 회복 샘
        var h = new Match(spec, "보통", new[] { 0 }, 1); var hp1 = h.players[0]; int full = spec.huntDefault; Check(h.enemies.Count == full, "처음 마리 수"); Check(h.enemies.All(x => x.maxHp == spec.hunt[0].hp && x.atk == spec.hunt[0].atk), "난이도 배수를 받지 않음");
        var spots = h.enemies.Select(x => x.home).ToList(); hp1.nextAttack = 1e9f; foreach (var x in h.enemies.ToArray()) { x.hp = .01f; h.Hit(hp1, x, 1); } Check(Math.Abs(hp1.silverEarned - full * spec.hunt[0].silver) < .01f, "사냥 실버");
        Run(h, .1f); Check(h.enemies.Count == 0, "잡으면 사라짐"); Run(h, spec.huntRespawn); Check(h.enemies.Count == full && h.enemies.All(x => spots.Any(o => V2.Dist(o, x.home) < .01f)), "같은 자리에 다시 나옴");
        float before = hp1.silverEarned; h.ChooseHunt(hp1, 3); h.Tick(); Check(h.enemies.Count == 0 && hp1.silverEarned == before, "바꾸면 보상 없이 사라짐"); Run(h, 1.2f); Check(h.enemies.Count == full && h.enemies.All(x => x.name == spec.hunt[2].name), "고른 사냥 스테이지가 나옴"); h.ChooseHunt(hp1, 99); Check(hp1.huntStage == 3, "없는 스테이지는 못 고름");
        for (int n = 1; n <= 4; n++) { h.ChooseHuntCount(hp1, n); Run(h, 1.2f); Check(h.enemies.Count == n, n + "마리 소환"); } h.ChooseHuntCount(hp1, 1); h.Tick(); Check(h.enemies.Count == 1, "줄이면 바로 사라짐"); h.ChooseHuntCount(hp1, 5); h.ChooseHuntCount(hp1, 0); Check(hp1.huntCount == 1, "1~4마리만");
        hp1.hp = hp1.maxHp * .3f; h.Tick(); Check(hp1.hp > hp1.maxHp * .99f && hp1.springReady > h.now, "회복 샘"); hp1.hp = hp1.maxHp * .3f; h.Tick(); Check(hp1.hp < hp1.maxHp * .4f, "샘 대기시간"); Run(h, spec.springCooldown + .1f); Check(hp1.hp > hp1.maxHp * .95f, "대기시간 뒤 다시 회복");
        h.CheatSkipPhase(); h.Tick(); h.ChooseHunt(hp1, 1); Check(h.phase == Phase.Fight && hp1.huntStage == 1 && !hp1.away, "웨이브 때도 본인 구역에서 사냥");

        // 포탈
        Check(h.PlayersAtTemple == 0, "신전에 아무도 없음"); h.Move(hp1, h.PortalPos(hp1)); Run(h, 4); Check(hp1.away && h.PlayersAtTemple == 1 && V2.Dist(hp1.pos, h.core.pos) < 8, "포탈로 신전에 감"); h.ChooseHunt(hp1, 2); Check(hp1.huntStage == 1, "신전에서는 사냥 스테이지를 못 바꿈");
        hp1.nextAttack = 1e9f; h.Move(hp1, h.ReturnPos); for (int i = 0; i < 600 && hp1.away; i++) h.Tick(); Check(!hp1.away && V2.Dist(hp1.pos, hp1.Home) < Rules.ZoneRadius, "돌아가는 포탈");
        var far = new Match(spec, "보통", new[] { 0 }, 1); far.CheatSkipPhase(); far.Tick(); Run(far, 3); var first = far.enemies.First(x => x.zoneOwner == null); Check(V2.Dist(first.pos, far.core.pos) > 25, "적이 멀리서 나옴"); float core0 = far.core.hp; Run(far, 30); Check(far.core.hp < core0 && !far.players[0].dead, "아무도 없으면 적이 신전을 공격");

        // 부활 10초, 있던 곳에서 일어남
        Check(spec.respawn == 10, "부활 10초"); far.CheatWarp(far.players[0]); var fp = far.players[0]; far.enemies.Clear(); fp.hp = .001f; fp.def = 0; var killer = Dummy(far, fp.pos + new V2(0, 1)); Run(far, 3); Check(fp.dead, "쓰러짐"); killer.dead = true; float left = fp.respawnAt - far.now; Check(left > 6 && left <= 10, "부활까지 " + left); Run(far, left + .1f); Check(!fp.dead && fp.away, "신전에서 부활");

        // 보스 스테이지: 5초 전 소집, 쓰러진 사람 제외, 포탈 잠김, 복귀
        var s4 = new Match(spec, "보통", new[] { 0, 3, 5 }, 1); s4.CheatStage(4); var (pa, pb, pc) = (s4.players[0], s4.players[1], s4.players[2]); foreach (var x in s4.players) x.nextAttack = 1e9f; while (s4.TimeLeft > 5.1f) s4.Tick(); Check(s4.PlayersAtTemple == 0, "5초 전까지는 그대로"); pb.dead = true; pb.hp = 0; pb.respawnAt = s4.now + 8; Run(s4, .2f);
        Check(pa.away && pc.away && !pb.away && s4.PlayersAtTemple == 2 && s4.phase == Phase.Prep, "5초 전에 소집, 쓰러진 사람은 제외"); Check(s4.PortalOpen && !s4.ReturnOpen, "소집 뒤에는 못 돌아감"); Run(s4, 8.2f); Check(s4.phase == Phase.Fight && s4.boss != null && !pb.dead && !pb.away, "본인 구역에서 부활");
        s4.events.Clear(); s4.Move(pb, s4.PortalPos(pb)); Run(s4, 6); Check(!pb.away && s4.events.Any(x => x.unit == pb && x.text == "알 수 없는 힘에 의해 포탈 사용이 불가능합니다"), "보스 스테이지에는 포탈 잠김");
        pa.dead = true; pa.respawnAt = 1e9f; s4.CheatSkipPhase(); s4.Tick(); Check(s4.phase == Phase.Reward, "보스 처치"); Run(s4, Rules.RewardSeconds + .1f); Check(s4.players.All(x => !x.away && !x.dead) && V2.Dist(pa.pos, s4.SpringPos(pa)) < .1f, "보스 뒤 회복 샘으로 복귀"); Run(s4, Rules.ReturnSeconds + .1f); Check(s4.phase == Phase.Victory, "마지막 보스 뒤 승리");
        var rd = new Match(spec, "보통", new[] { 0 }, 1); rd.Ready(rd.players[0]); rd.Tick(); Check(rd.InPrep && rd.TimeLeft <= 5, "바로 시작은 5초 뒤");
        var ds = Arena(spec, 1); var dp = ds.players[0]; ds.UseSkill(dp, 1, dp.pos + new V2(0, 5)); ds.CheatWarp(dp); Run(ds, 1); Check(V2.Dist(dp.pos, dp.Home) < Rules.ZoneRadius, "돌진 중 순간이동해도 되돌아가지 않음");

        // 스킬 30개가 모두 써지고, 피해 스킬은 피해를 준다
        for (int c = 0; c < 6; c++) for (int k = 0; k < 5; k++)
        {
            var m = Arena(spec, c); var p = m.players[0]; m.enemies.Clear(); string n = p.ch.def.skills[k].name;
            var e = Dummy(m, p.pos + new V2(0, 2.2f)); m.Stop(p); p.nextAttack = 1e9f; p.nextMark = 1e9f; e.nextAttack = 1e9f;
            Check(m.UseSkill(p, k, e.pos), n + " 사용"); Check(p.cd[k] > 0, n + " 대기시간"); Check(!m.UseSkill(p, k, e.pos), n + " 대기 중 재사용 금지"); e.mob = Still(e.mob); Run(m, 7);
            float want = spec.raw["character"][p.ch.name]["skills"][CharDef.Keys[k].ToString()][0].F / 100;
            if (n == "결정타") want = 7; float got = p.dealt / (spec.baseAttack * 1.3f * p.ch.selfAmp);
            Check(want == 0 ? got == 0 : got >= want * .98f && got <= want * 1.52f, $"{p.ch.name} {n} 피해 {got * 100:0}% (표 {want * 100:0}%)");
        }

        // 군중제어, 방벽, 가두기
        var w = Arena(spec, 3); w.enemies.Clear(); var wp = w.players[0]; w.UseSkill(wp, 1, wp.pos + new V2(0, 5)); Run(w, .8f); wp.holdUntil = 1e9f; Check(w.walls.Count == 1, "방벽이 섬");
        var we = Dummy(w, wp.pos + new V2(0, 5)); wp.nextAttack = 1e9f; Run(w, 2); Check(V2.Dist(we.pos, wp.pos) > 2.4f, "방벽이 적을 막음"); Run(w, 3); Check(V2.Dist(we.pos, wp.pos) < 2.4f, "방벽이 사라지면 지나감");
        var g = Arena(spec, 4); g.enemies.Clear(); var gp = g.players[0]; var ge = Dummy(g, gp.pos + new V2(0, 6)); ge.mob = Still(ge.mob); gp.nextAttack = 1e9f; g.UseSkill(gp, 1, ge.pos); Run(g, 1); Check(V2.Dist(ge.pos, gp.pos) < 2.5f, "사슬이 끌어옴");
        var q = Arena(spec, 3); q.enemies.Clear(); var qp = q.players[0]; var qe = Dummy(q, qp.pos + new V2(0, 1.5f)); q.UseSkill(qp, 0, qe.pos); Run(q, .4f); Check(qe.Get(Buff.Stun, q.now) > 0, "방패치기 기절");

        // 여럿: 부활과 회복, 동료 강화
        var t = Arena(spec, 5, 3); t.enemies.Clear(); var t1 = t.players[1]; t1.dead = true; t1.hp = 0; t1.respawnAt = 1e9f; t.UseSkill(t.players[0], 4, t1.pos); Run(t, 1); Check(!t1.dead && t1.hp > 0, "영웅의 노래 부활");
        Check(new Match(spec, "보통", new[] { 0, 1, 2, 3, 4, 5 }, 1).Gates == 3, "적 나오는 곳 세 군데");

        // 맵 1안: 땅 밖으로 못 나가고, 모든 자리가 땅 안에 있다
        var mp = new Match(spec, "보통", new[] { 0, 1, 2, 3, 4, 5 }, 1); var m1 = mp.players[1]; bool In(V2 v, V2 c0, float r0) => Math.Abs(v.x - c0.x) <= r0 && Math.Abs(v.y - c0.y) <= r0;
        foreach (var v in new[] { mp.SpringPos(m1), mp.PortalPos(m1), mp.CampPos(m1) }) Check(In(v, m1.Home, Rules.ZoneRadius), "본인 구역 안의 자리");
        foreach (var v in Rules.Gates.Concat(new[] { Rules.Temple, Rules.Return, Rules.Boss }).Concat(mp.players.Select(mp.ArrivePos))) Check(In(v, default, Rules.ArenaRadius), "공용 전투구역 안의 자리");
        m1.nextAttack = 1e9f; foreach (var x in mp.enemies) if (x.zoneOwner == m1) x.dead = true; mp.Move(m1, m1.Home + new V2(-99, 99)); Run(mp, 10); Check(V2.Dist(m1.pos, m1.Home + new V2(-14.5f, 14.5f)) < .1f, "네모난 땅의 모서리에서 멈춤 " + (m1.pos - m1.Home).x + "," + (m1.pos - m1.Home).y);

        // 시간 초과와 패배
        var o = new Match(spec, "보통", new[] { 0 }, 1); o.CheatSkipPhase(); o.Tick(); o.players[0].dead = true; o.players[0].respawnAt = 1e9f; Run(o, 61); Check(o.core.hp < o.core.maxHp && o.phase != Phase.Fight, "시간 초과 피해"); 
        var z = new Match(spec, "보통", new[] { 0 }, 1); z.CheatSkipPhase(); z.Tick(); z.core.hp = .001f; Dummy(z, z.core.pos + new V2(0, 3)); z.players[0].dead = true; z.players[0].respawnAt = 1e9f; Run(z, 5); Check(z.phase == Phase.Defeat, "거점이 무너지면 패배");
    }

    static Enemy Dummy(Match m, V2 at) { var s = m.spec.enemies["진흙 졸개"]; var e = new Enemy { id = 9999, mob = s, name = s.name, pos = at, prev = at, hp = 1e7f, maxHp = 1e7f, atk = 2 }; m.enemies.Add(e); return e; }
    static Spec.Mob Still(Spec.Mob m) => new Spec.Mob { name = m.name, hp = m.hp, atk = 0, interval = 99, move = 0, range = 1.5f, aim = m.aim };
}

/// <summary>평범한 사람 흉내. 0.15초마다 판단하고, 예고된 큰 공격은 반응이 늦거나 가끔 놓친다.</summary>
class Bot
{
    readonly Match m; readonly Player p; readonly Random r; float next; readonly Dictionary<int, bool> dodge = new Dictionary<int, bool>();
    public Bot(Match m, Player p, int seed) { this.m = m; this.p = p; r = new Random(seed); }

    public void Think()
    {
        if (m.now < next) return; next = m.now + .15f; if (p.dead) return;
        bool boss = m.spec.IsBoss(m.stage), home = !p.away;
        if (home)
        {
            Shop(); PickHunt(); bool leave = !boss && (m.phase == Phase.Fight || m.InPrep && m.TimeLeft < 6);
            if (p.springReady <= m.now && p.hp < p.maxHp * (leave || boss && m.TimeLeft < 9 ? .75f : .4f)) { m.Move(p, m.SpringPos(p)); return; }
            if (leave) { m.Move(p, m.PortalPos(p)); return; }
        }
        else if (m.ReturnOpen && (m.phase == Phase.Reward || m.InPrep && m.TimeLeft > 15)) { m.Move(p, m.ReturnPos); return; }
        foreach (var t in m.telegraphs)
        {
            if (!dodge.TryGetValue(t.id, out bool will)) dodge[t.id] = will = r.NextDouble() < .8; if (!will || m.now < t.start + .3f || !t.Contains(p.pos, .6f)) continue;
            var o = p.pos - t.pos; float l = o.Len; V2 to = t.half < 180 ? p.pos + (V2.Dot(o, t.dir.Right) >= 0 ? t.dir.Right : t.dir.Right * -1) * 6 : t.inner > 0 && l < 6 ? t.pos + o.Norm * (t.inner - 1) : t.pos + o.Norm * (t.radius + 1.5f);
            m.Move(p, to); return;
        }
        var e = home ? m.Nearest(p.pos, 40) : Pick(); if (e == null) { if (!home && V2.Dist(p.pos, m.core.pos) > 8) m.Move(p, m.ArrivePos(p)); return; }
        float d = V2.Dist(e.pos, p.pos) - e.radius; int near = m.enemies.Count(x => !x.dead && V2.Dist(x.pos, e.pos) < 3.5f), around = m.enemies.Count(x => !x.dead && V2.Dist(x.pos, p.pos) < 4.5f);
        for (int k = 4; k >= 0; k--)
        {
            if (!p.unlocked[k] || p.cd[k] > 0) continue; var s = p.ch.def.skills[k]; bool big = e.boss != null;
            if (k == 4 && !big && near < 4) continue; if (home && k == 4) continue;
            if (s.name == "뒤로 뛰기" || s.name == "연막 도약") { if (around < 2 || home) continue; m.UseSkill(p, k, s.name == "뒤로 뛰기" ? e.pos : p.pos + (p.pos - e.pos)); return; }
            if (s.name == "받아치기" && p.hp > p.maxHp * .7f && d > 2) continue; if (s.name == "수호의 노래") { if (around > 0) m.UseSkill(p, k, p.pos); continue; }
            float reach = s.cast == Cast.Self ? Math.Max(2, s.radius - 1) : s.range; if (d > reach) continue;
            if (m.UseSkill(p, k, e.pos)) return;
        }
        // 원거리는 붙은 적에게서 조금씩 물러난다
        if (p.ch.range > 3 && !home && d < 2.2f && m.now < p.nextAttack - .4f) { m.Move(p, p.pos + (p.pos - e.pos).Norm * 3); return; }
        if (p.focus != e && m.now >= p.nextAttack - .1f) m.Attack(p, e); else if (p.focus == null && !p.hasMove) m.Attack(p, e);
    }

    Enemy Pick() { Enemy best = null; float v = 1e9f; foreach (var e in m.enemies) { if (e.dead || e.zoneOwner != null) continue; float d = V2.Dist(e.pos, p.pos) + V2.Dist(e.pos, m.core.pos) * .4f + (e.boss != null ? 3 : 0); if (d < v) { v = d; best = e; } } return best; }

    /// <summary>한 무리를 잡는 동안 체력의 절반을 잃지 않는 곳 가운데, 시간당 실버가 가장 많은 사냥 스테이지를 고른다.</summary>
    void PickHunt()
    {
        if (m.now < nextHunt) return; nextHunt = m.now + 8; int best = 1, bestN = 1; float v = 0;
        for (int i = 1; i <= m.spec.hunt.Count; i++) for (int n = 1; n <= m.spec.huntMax; n++) { if (HuntFix > 0 && i != HuntFix || CountFix > 0 && n != CountFix) continue; var (gain, loss) = Guess(m, p, m.spec.hunt[i - 1], n); if (gain > v && loss < HuntRisk || v == 0) { v = gain; best = i; bestN = n; } }
        m.ChooseHunt(p, best); m.ChooseHuntCount(p, bestN); used[best - 1]++; count[bestN - 1]++;
    }
    public static float HuntRisk = .5f; public static int HuntFix = 0, CountFix = 0; public static readonly int[] used = new int[20], count = new int[4]; float nextHunt;
    static (float gain, float loss) Guess(Match m, Player p, Spec.Mob h, int n)
    {
        float skills = 0; for (int k = 0; k < 4; k++) if (p.unlocked[k]) { var row = m.spec.raw["character"][p.ch.name]["skills"][CharDef.Keys[k].ToString()]; skills += row[0].F / 100 / row[1].F * Math.Min(n, row[2].F); }
        float dps = m.AttackPower(p) * m.spec.HuntMult(p.ch.cls, p.tier[0]) * p.ch.selfAmp * (p.ch.basicPerSec * m.AttackSpeed(p) + skills) * m.spec.defBase / (m.spec.defBase + h.def), kill = n * h.hp / dps + n * .3f, cycle = Math.Max(kill, m.spec.huntRespawn + kill / n);
        float hurt = h.atk / h.interval * n * .6f * kill * m.spec.defBase / (m.spec.defBase + m.Defense(p)); return (n * h.silver / cycle, hurt / p.maxHp);
    }

    void Shop()
    {
        int[] plan = { 1, 100, 2, 101, 3, 103, 104, 105, 102, 4 }; // 1~4 스킬, 100부터 장비
        foreach (int x in plan)
        {
            if (x < 100) { if (p.unlocked[x]) continue; if (p.silver >= m.SkillPrice(x)) m.Unlock(p, x); return; }
            var s = (Slot)(x - 100); if (p.tier[x - 100] >= m.unlockedTier) continue; if (p.silver >= m.GearPrice(s, p.tier[x - 100] + 1)) m.Buy(p, s); return;
        }
    }
}
