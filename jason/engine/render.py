"""Frame renderer + encoder for one episode.

python render.py 1            -> out/jason/ep01.mp4 (+ .srt)
"""
import math, os, re, subprocess, sys, wave
import numpy as np
import cairo

sys.path.insert(0, os.path.dirname(__file__))
import draw, scenes, inserts, script, timeline, sound, motion, fx   # noqa: E402
from draw import rgb, set_c, ep_part                     # noqa: E402
from scenes import W, H, text, glow, rect, rrect         # noqa: E402

FPS = timeline.FPS
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "out", "jason")
YEL = (1.0, 0.84, 0.3)
NAMES = {cid: c["name"].split()[0].upper() if cid in ("jason", "ruth", "ben", "mark", "elena", "victor", "nina", "leo",
                                                       "frank", "arthur", "celeste")
         else c["name"].upper() for cid, c in draw.CHARS.items()}
NAMES["ellis"] = "D.I. ELLIS"


# ------------------------------------------------------------------ helpers
def norm_tok(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def align_words(text_, words, start, end):
    """Map displayed tokens (with punctuation) to TTS word timings."""
    toks = text_.split()
    out = []
    j = 0
    for k, tk in enumerate(toks):
        nt = norm_tok(tk)
        hit = None
        for look in range(j, min(j + 4, len(words))):
            nw = norm_tok(words[look]["text"])
            if nw and (nw in nt or nt in nw):
                hit = look
                break
        if hit is not None:
            out.append(dict(text=tk, start=words[hit]["start"], end=words[hit]["end"]))
            j = hit + 1
        else:
            out.append(dict(text=tk, start=None, end=None))
    # fill gaps by interpolation
    n = len(out)
    for i, w in enumerate(out):
        if w["start"] is None:
            prev = next((out[p]["end"] for p in range(i - 1, -1, -1) if out[p]["start"] is not None), start)
            nxt = next((out[p]["start"] for p in range(i + 1, n) if out[p]["start"] is not None), end)
            w["start"], w["end"] = prev, max(prev + 0.05, (prev + nxt) / 2)
    return out


def chunks(words, maxc=30, maxw=6):
    res, cur = [], []
    for w in words:
        cand = cur + [w]
        if cur and (len(" ".join(x["text"] for x in cand)) > maxc or len(cand) > maxw):
            res.append(cur)
            cur = [w]
        else:
            cur = cand
        if w["text"][-1] in ".?!":
            res.append(cur)
            cur = []
    if cur:
        res.append(cur)
    return res


def envelope(a, sr):
    hop = sr // FPS
    n = len(a) // hop + 1
    e = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    e = e / (np.percentile(e, 95) + 1e-6)
    return np.clip((e - 0.12) * 1.3, 0, 1)


def blink_at(t, seed):
    period = 3.1 + (seed % 7) * 0.37
    ph = (t + seed * 0.71) % period
    return max(0.0, 1 - abs(ph - 0.08) / 0.08) if ph < 0.16 else 0.0


# ------------------------------------------------------------------ static overlays
def make_vignette():
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sf)
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.45, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g)
    c.paint()
    g = cairo.LinearGradient(0, H * 0.62, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g)
    c.paint()
    return sf


def make_grain(k):
    out = []
    r = np.random.default_rng(k)
    for i in range(6):
        n = (r.random((H // 2, W // 2)) * 255).astype(np.uint8)
        a = np.zeros((H // 2, W // 2, 4), np.uint8)
        a[..., 0] = a[..., 1] = a[..., 2] = (n.astype(np.uint16) * 16 // 255).astype(np.uint8)  # premultiplied
        a[..., 3] = 16
        sf = cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, W // 2, H // 2)
        out.append(sf)
    return out


GRADE = {1: ((0.55, 0.68, 0.85), 0.10), 2: ((0.6, 0.8, 0.7), 0.06), 3: ((0.95, 0.6, 0.35), 0.07)}


# ------------------------------------------------------------------ episode
class Episode:
    def __init__(self, num):
        ep = [e for e in script.parse() if e["num"] == num][0]
        self.ep = ep
        self.num = num
        self.part = ep_part(num)
        self.tl = timeline.build(ep)
        self.total = self.tl["total"]
        self.body_end = self.tl["body_end"]
        self.lines, self.sfx = [], []
        for s in self.tl["shots"]:
            for e in s["events"]:
                if e["type"] == "line":
                    e["env"] = envelope(e["audio"], sound.SR)
                    e["aligned"] = align_words(e["text"], e["words"], e["start"], e["end"])
                    e["shot"] = s
                    self.lines.append(e)
                else:
                    self.sfx.append(e)
        self.caps = []
        for e in self.lines:
            for ch in chunks(e["aligned"]):
                self.caps.append(dict(words=ch, line=e, start=ch[0]["start"] - 0.06, end=ch[-1]["end"] + 0.25))
        for i in range(len(self.caps) - 1):
            self.caps[i]["end"] = min(self.caps[i]["end"], self.caps[i + 1]["start"] - 0.01)
        self.vign = make_vignette()
        self.grain = make_grain(num)
        self.build_actors()

    # -------------------------------------------------------------- blocking
    @staticmethod
    def layout(s):
        cam = s.get("cam", "wide")
        cast = s.get("cast", [])
        if cam == "cu":
            return {m["id"]: (540, 0.56) for m in cast[:1]}
        if cam == "two":
            px = {"L": 290, "R": 790, "C": 540}
            return {m["id"]: (px[m["pos"]], 0.5) for m in cast}
        px = {"L": 200, "C": 540, "R": 880}
        return {m["id"]: (px[m["pos"]], 0.44) for m in cast}

    def build_actors(self):
        """Blocking for every scene shot: who stands where, at what depth, and who walks in.

        A single-character shot in a room where others are present becomes a depth-staged
        frame: the speaker in the foreground, the listener further back, both in the scene."""
        shots = self.tl["shots"]
        scene_idx = [i for i, s in enumerate(shots) if s["kind"] == "scene"]
        prev = None
        seen, last_side, last_expr = set(), {}, {}
        for n, k in enumerate(scene_idx):
            s = shots[k]
            nxt = shots[scene_idx[n + 1]] if n + 1 < len(scene_idx) else None
            new_loc = prev is None or prev["loc"] != s["loc"]
            if new_loc:
                seen, last_side = set(), {}
            prev_ids = set(seen)
            cast = s.get("cast", [])
            cam = s.get("cam", "wide")
            stage = []
            s["dof"] = False
            if cam == "cu" and cast:
                X = cast[0]
                around = set(seen) | ({m["id"] for m in nxt.get("cast", [])} if nxt and nxt["loc"] == s["loc"] else set())
                around.discard(X["id"])
                partner = None
                if around:
                    pref = [m["id"] for m in (prev.get("cast", []) if prev and not new_loc else [])] + \
                           [m["id"] for m in (nxt.get("cast", []) if nxt and nxt["loc"] == s["loc"] else [])]
                    partner = next((c_ for c_ in pref if c_ in around), sorted(around)[0])
                s["dof"] = True
                if partner:
                    side = last_side.get(X["id"]) or (-last_side[partner] if partner in last_side else (-1 if n % 2 else 1))
                    stage.append(dict(id=partner, x=540 - side * 270, sc=0.42, dy=-130, expr=last_expr.get(partner, "neutral"),
                                      flags=[], pos="R" if side < 0 else "L", depth="back"))
                    stage.append(dict(id=X["id"], x=540 + side * 190, sc=0.58, dy=25, expr=X["expr"], flags=X["flags"],
                                      pos="L" if side < 0 else "R", depth="front"))
                    last_side[X["id"]], last_side[partner] = side, -side
                else:
                    stage.append(dict(id=X["id"], x=540, sc=0.56, dy=0, expr=X["expr"], flags=X["flags"], pos="C", depth="front"))
            else:
                if cam == "two":
                    px, sc = {"L": 290, "R": 790, "C": 540}, 0.5
                else:
                    px, sc = {"L": 200, "C": 540, "R": 880}, 0.44
                for m in cast:
                    stage.append(dict(id=m["id"], x=px[m["pos"]], sc=sc, dy=0, expr=m["expr"], flags=m["flags"],
                                      pos=m["pos"], depth="mid"))
                    last_side[m["id"]] = -1 if px[m["pos"]] < 540 else 1 if px[m["pos"]] > 540 else last_side.get(m["id"], -1)
            s["stage"] = stage
            # a visible character on a call holds the phone for the whole call in this shot
            inshot = [e for e in self.lines if s["start"] - 0.2 <= e["start"] < s["end"]]
            ids = {st_["id"] for st_ in stage}
            pl = [e for e in inshot if "phone" in e["flags"]]
            callers = [e for e in pl if e["who"] not in ids]
            s["phone_win"] = {}
            for st_ in stage:
                own_call = [e for e in pl if e["who"] == st_["id"]]
                talks = [e for e in inshot if e["who"] == st_["id"] and "vo" not in e["flags"]]
                if own_call or (callers and (talks or len(stage) == 1)):
                    span = pl + talks
                    s["phone_win"][st_["id"]] = (min(e["start"] for e in span), max(e["end"] for e in span))
            s["solo"] = len(stage) == 1
            s["actors"] = {}
            for st_ in stage:
                cid = st_["id"]
                enter = None
                if st_["depth"] != "back":
                    if new_loc:
                        side = -1 if st_["x"] < 540 else 1 if st_["x"] > 540 else (-1 if k % 2 else 1)
                        enter = st_["x"] + side * 230 * st_["sc"] / 0.5
                    elif cid not in prev_ids:
                        enter = -160 if st_["x"] <= 540 else W + 160
                seated = cid == "mark" and self.num >= 31        # twenty years on: Mark in a wheelchair
                if seated:
                    enter = None
                lk = draw.CHARS[cid]["look"]
                s["actors"][cid] = motion.Actor(cid, st_["x"], st_["sc"], s, self.lines, st_["expr"], enter,
                                                bool(lk.get("female")), cid == "elena" and s["loc"] == "bridal")
                if seated:
                    s["actors"][cid].walks, s["actors"][cid].seated = [], True
            for m in cast:
                last_expr[m["id"]] = m["expr"]
            seen |= {m["id"] for m in cast}
            prev = s
        # location changes -> short dip through black
        self.dips = []
        for n in range(1, len(scene_idx)):
            a_, b_ = shots[scene_idx[n - 1]], shots[scene_idx[n]]
            if a_["loc"] != b_["loc"] and scene_idx[n] == scene_idx[n - 1] + 1:
                self.dips.append(b_["start"])

    # -------------------------------------------------------------- state
    def shot_at(self, t):
        for s in self.tl["shots"]:
            if s["start"] <= t < s["end"]:
                return s
        return self.tl["shots"][-1]

    def talking(self, t):
        """{cid: mouth} for characters whose line is playing now."""
        out = {}
        for e in self.lines:
            if e["start"] <= t < e["end"] and "vo" not in e["flags"]:
                i = int((t - e["start"]) * FPS)
                out[e["who"]] = float(e["env"][min(i, len(e["env"]) - 1)])
        return out

    def exprs(self, s, t):
        ex = {m["id"]: m["expr"] for m in s.get("cast", [])}
        lie = {}
        for e in s["events"]:
            if e["type"] == "line" and e["start"] <= t + 0.05:
                if e["expr"]:
                    ex[e["who"]] = e["expr"]
                if "lie" in e["flags"]:
                    lie[e["who"]] = (e["start"], e["end"])
        return ex, lie

    def flash(self, t):
        for e in self.sfx:
            if e["name"] in ("red", "green") and 0 <= t - e["start"] < 0.35:
                k = 1 - (t - e["start"]) / 0.35
                return (rgb("#E0262B") if e["name"] == "red" else rgb("#0F8A5F")), k
        return None, 0

    # -------------------------------------------------------------- drawing
    def draw_scene(self, c, s, t):
        lt = t - s["start"]
        dur = s["end"] - s["start"]
        p = lt / max(dur, 0.01)
        e_ = p * p * (3 - 2 * p)
        z = 1.0 + (0.05 if s.get("push") else 0.02) * e_ + 0.025 * max(0, 1 - lt / 0.25)
        talk = self.talking(t)
        ex, lie = self.exprs(s, t)
        stage = s["stage"]
        feet = min(1450, scenes.floor_y(s["loc"]) + 150)
        fy = feet - 600
        dr = (1 if int(s["start"] * 10) % 2 else -1) * 30 * (p - 0.5) if dur > 4 else 0.0
        lcol = scenes.loc_light(s["loc"])
        # background plate: slower than the characters (parallax), soft focus on close staging
        c.save()
        zb = 1.04 + (z - 1.0) * 0.5
        c.translate(W / 2 + dr * 0.4, fy)
        c.scale(zb, zb)
        c.translate(-W / 2, -fy)
        bg = scenes.background_soft if s.get("dof") else scenes.background
        c.set_source_surface(bg(s["loc"], s.get("variant", "")), 0, 0)
        c.paint()
        fx.draw(c, t, s["loc"], lcol, scenes.floor_y(s["loc"]))
        c.restore()
        # characters
        c.save()
        zc = z * (1.03 if dur > 4 else 1.0)
        c.translate(W / 2 + dr, fy)
        c.scale(zc, zc)
        c.translate(-W / 2, -fy)
        xs = {st_["id"]: s["actors"][st_["id"]].root(t)[0] for st_ in stage}
        for m in stage:
            cid = m["id"]
            act = s["actors"][cid]
            sc = act.s
            speaking = cid in talk
            env = talk.get(cid, 0.0)
            # lie tell (shot flag or line flag): rise 0.45 s, lower after the line
            L = 0.0
            if "lie" in m["flags"]:
                L = min(1, max(0, (lt - 0.3) / 0.45))
            for e in act.lines:
                if "lie" in e["flags"] and e["start"] - 0.2 <= t <= e["end"] + 1.0 and e["start"] < s["end"]:
                    up = min(1, max(0, (t - e["start"] + 0.1) / 0.45))
                    down = min(1, max(0, (e["end"] + 1.0 - t) / 0.45))
                    L = max(L, min(up, down))
            ph = 0.0
            win = s.get("phone_win", {}).get(cid)
            if win and win[0] - 0.5 <= t <= win[1] + 0.6:     # whole call: phone stays at the ear
                ph = max(0.0, min(1, (t - win[0] + 0.5) / 0.4, (win[1] + 0.6 - t) / 0.4))
            x0, wd0, _ = act.root(t)
            look = 0.0
            others = [o for o in xs if o != cid]
            if wd0:
                look = 0.6 * wd0
            else:
                spk = [o for o in talk if o in xs and o != cid]
                tgt = spk[0] if spk else (min(others, key=lambda o: abs(xs[o] - x0)) if others else None)
                if tgt is not None:
                    look = max(-0.6, min(0.6, (xs[tgt] - x0) / 380))
                    if not spk and not speaking:
                        look *= 0.7
            x, pose = act.pose(t, env, speaking, L, ph, look, ex.get(cid, m["expr"]))
            if "phoneout" in m["flags"]:                  # holds the ringing phone out to the other person
                k_ = max(0.0, min(1.0, (lt - 0.3) / 0.5))
                k_ = k_ * k_ * (3 - 2 * k_)
                hx_, hy_ = pose["hands"][-1]
                tx_, ty_ = act.sh + 120, 640
                pose["hands"][-1] = (hx_ + (tx_ - hx_) * k_, hy_ + (ty_ - hy_) * k_)
                if k_ > 0.35:
                    pose["phone_out"] = (-1,)
                    pose["open"] = tuple(sg for sg in pose.get("open", ()) if sg != -1)
            look = pose.get("look", look)
            y = feet + m["dy"] - 1612 * sc
            st = dict(expr=ex.get(cid, m["expr"]), mouth=env * 0.55 if speaking else 0.0,
                      blink=blink_at(t, sum(map(ord, cid)) % 97), look=look, light_dir=-1 if x > 540 else 1,
                      light_col=lcol, rim=0.65, full=True, pose=pose)
            if act.gown:
                st["gown"] = True
            if "tie" in m["flags"]:
                st["tie_override"] = draw.CHARS["jason"]["accent"]
            if m["depth"] == "back":
                # further away: drawn through a little atmosphere
                c.push_group()
                draw.draw_character(c, cid, self.num, x, y, sc, st)
                pat = c.pop_group()
                c.set_source(pat)
                c.paint()
                c.set_source_rgba(lcol[0] * 0.35, lcol[1] * 0.35, lcol[2] * 0.4, 0.22)
                c.mask(pat)
            else:
                draw.draw_character(c, cid, self.num, x, y, sc, st)
        fg = scenes.foreground(s["loc"], s.get("variant", ""))
        if fg is not None:
            c.set_source_surface(fg, 0, 0)
            c.paint()
        c.restore()
        if scenes.loc_rain(s["loc"]):
            inserts.rain(c, t)

    def draw_insert(self, c, s, t):
        lt = t - s["start"]
        dur = s["end"] - s["start"]
        talk = self.talking(t)
        chars = {cid: dict(mouth=v * 0.55) for cid, v in talk.items()}
        for cid in ("mark", "elena", "ben", "anchor", "leo", "ruth", "nina", "victor", "jason"):
            chars.setdefault(cid, {})["blink"] = blink_at(t, sum(map(ord, cid)) % 97)
        level = max(talk.values()) if talk else 0.0
        st = dict(chars=chars, level=level)
        c.save()
        p = lt / max(dur, 0.01)
        e_ = p * p * (3 - 2 * p)
        z = 1 + 0.025 * max(0, 1 - lt / 0.25) + 0.07 * e_          # slow push-in over the insert
        dx = (1 if int(s["start"] * 10) % 2 else -1) * 30 * (e_ - 0.5)
        dy = 10 * math.sin(lt * 1.1)                                 # handheld float
        c.translate(W / 2 + dx, H / 2 + dy)
        c.scale(z, z)
        c.translate(-W / 2, -H / 2)
        inserts.INSERTS[s["insert"]](c, s.get("args", {}), lt, dur, self.num, st)
        c.restore()

    def draw_caption(self, c, t, insert):
        cap = next((k for k in self.caps if k["start"] <= t < k["end"]), None)
        if not cap:
            return
        e = cap["line"]
        flags = e["flags"]
        y0 = 1560 if not insert else 1720
        size = 60
        vo = "vo" in flags
        c.select_font_face("Inter", cairo.FONT_SLANT_ITALIC if vo else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(size)
        words = cap["words"]
        widths = [c.text_extents(w["text"] + " ").x_advance for w in words]
        tw = sum(widths) - c.text_extents(" ").x_advance
        maxw = 960
        lines_, cur, cw = [], [], 0
        for w, wd in zip(words, widths):
            if cur and cw + wd > maxw:
                lines_.append((cur, cw))
                cur, cw = [], 0
            cur.append((w, wd))
            cw += wd
        lines_.append((cur, cw))
        k = min(1, (t - cap["start"]) / 0.08)
        bh = 78 * len(lines_) + 30
        bw = max(lw for _, lw in lines_) + 60
        rrect(c, W / 2 - bw / 2, y0 - 62, bw, bh, 22, (0, 0, 0), 0.5 * k)
        # speaker tag
        who = e["who"]
        tag = NAMES.get(who, who.upper())
        if vo:
            tag = "JASON (THINKING)"
        elif "phone" in flags:
            tag += " · PHONE"
        elif "rec" in flags:
            tag += " · RECORDING"
        acc = rgb(draw.CHARS[who]["accent"])
        if who == "jason":
            acc = rgb(draw.catalog(draw.goodness("jason", self.num))["hex"])
            if sum(acc) < 0.9:
                acc = (0.62, 0.68, 0.8)
        c.select_font_face("Oswald", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(30)
        tg = c.text_extents(tag).x_advance
        rrect(c, W / 2 - tg / 2 - 16, y0 - 108, tg + 32, 44, 10, (0.05, 0.05, 0.06), 0.85 * k)
        rect(c, W / 2 - tg / 2 - 16, y0 - 108, 6, 44, acc, k)
        text(c, tag, W / 2, y0 - 75, 30, (0.95, 0.95, 0.97), font="Oswald", bold=False, align="c", alpha=k)
        for li, (ln, lw) in enumerate(lines_):
            x = W / 2 - lw / 2
            y = y0 + li * 78
            for w, wd in ln:
                active = w["start"] <= t < w["end"] + 0.05
                col = YEL if active else ((0.86, 0.88, 0.92) if vo else (1, 1, 1))
                c.select_font_face("Inter", cairo.FONT_SLANT_ITALIC if vo else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
                c.set_font_size(size)
                c.move_to(x, y)
                c.text_path(w["text"])
                c.set_source_rgba(0, 0, 0, 0.9 * k)
                c.set_line_width(7)
                c.stroke_preserve()
                c.set_source_rgba(*col, k)
                c.fill()
                x += wd

    def draw_title(self, c, t):
        if t > 3.0:
            return
        k = min(1, t / 0.25) * min(1, (3.0 - t) / 0.4)
        rrect(c, 250, 120, 580, 170, 20, (0, 0, 0), 0.55 * k)
        text(c, "J A S O N", W / 2, 196, 64, (1, 1, 1), font="Anton", bold=False, align="c", alpha=k)
        text(c, f"EPISODE {self.num:02d}  ·  {self.ep['title'].upper()}", W / 2, 252, 30,
             rgb(draw.catalog(draw.goodness("jason", self.num))["hex"]) if self.num < 16 else (0.65, 0.72, 0.9),
             font="Oswald", bold=False, align="c", alpha=k)

    def draw_end(self, c, t):
        lt = t - self.body_end
        k = min(1, lt / 0.35)
        rect(c, 0, 0, W, H, (0, 0, 0), k)
        if lt > 0.25:
            k2 = min(1, (lt - 0.25) / 0.3)
            text(c, "J A S O N", W / 2, 900, 120, (1, 1, 1), font="Anton", bold=False, align="c", alpha=k2)
            msg = "THE END" if self.num >= 30 else "TO BE CONTINUED"
            text(c, msg, W / 2, 990, 44, (0.8, 0.8, 0.85), font="Oswald", bold=False, align="c", alpha=k2)
            if self.num < 30:
                text(c, f"NEXT  ·  EPISODE {self.num + 1:02d}", W / 2, 1060, 36, rgb("#0F8A5F") if self.num == 29 else (0.6, 0.65, 0.75),
                     font="Oswald", bold=False, align="c", alpha=k2)

    def frame(self, c, fi):
        t = fi / FPS
        c.set_source_rgb(0, 0, 0)
        c.paint()
        s = self.shot_at(min(t, self.body_end - 1e-3))
        if s["kind"] == "scene":
            self.draw_scene(c, s, t)
        else:
            self.draw_insert(c, s, t)
        tint, a = GRADE[self.part]
        set_c(c, tint, a)
        c.set_operator(cairo.OPERATOR_SOFT_LIGHT)
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        for d in self.dips:                          # location change: dip through black
            if d - 0.12 <= t < d + 0.22:
                k_ = (d - t) / 0.12 if t < d else 1 - (t - d) / 0.22
                c.set_source_rgba(0, 0, 0, max(0.0, min(1.0, 1 - k_)) if t < d else max(0.0, min(1.0, k_)))
                c.paint()
        col, k = self.flash(t)
        if col:
            set_c(c, col, 0.35 * k)
            c.paint()
        c.set_source_surface(self.vign, 0, 0)
        c.paint()
        c.save()
        c.scale(2, 2)
        c.set_source_surface(self.grain[0], 0, 0)
        c.paint()
        c.restore()
        if t < self.body_end:
            self.draw_caption(c, t, s["kind"] == "insert")
            self.draw_title(c, t)
        else:
            self.draw_end(c, t)

    # -------------------------------------------------------------- output
    def write_srt(self, path):
        def ts(x):
            ms = int(round(x * 1000))
            return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
        with open(path, "w") as f:
            for i, k in enumerate(self.caps, 1):
                e = k["line"]
                who = "JASON (V.O.)" if "vo" in e["flags"] else NAMES.get(e["who"], e["who"].upper())
                f.write(f"{i}\n{ts(k['start'])} --> {ts(k['end'])}\n{who}: {' '.join(w['text'] for w in k['words'])}\n\n")

    def render(self, out_dir=OUT, frames=None):
        os.makedirs(out_dir, exist_ok=True)
        base = os.path.join(out_dir, f"ep{self.num:02d}")
        audio = sound.mix(self.tl, self.num, self.part)
        wav = base + ".wav"
        with wave.open(wav, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(sound.SR)
            w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
        self.write_srt(base + ".srt")
        nf = int(round(self.total * FPS))
        rng_ = range(nf) if frames is None else frames
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a",
               "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
               "-af", "loudnorm=I=-14:TP=-1.0:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
               base + ".mp4"]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(sf)
        for fi in rng_:
            self.frame(c, fi)
            sf.flush()
            p.stdin.write(sf.get_data())
        p.stdin.close()
        p.wait()
        os.remove(wav)
        return base + ".mp4"


def still(num, t, path):
    ep = Episode(num)
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sf)
    ep.frame(c, int(t * FPS))
    sf.write_to_png(path)


if __name__ == "__main__":
    for n in [int(x) for x in sys.argv[1:]]:
        e = Episode(n)
        print(f"ep{n:02d}: {e.total:.1f}s ->", e.render())
