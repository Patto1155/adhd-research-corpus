"""Step 2: feature extraction for HYPERAKTIV (follows PREREGISTRATION.md sections 4.x)."""
import sys, glob, os, json
import numpy as np, pandas as pd

RAW = sys.argv[1] if len(sys.argv) > 1 else "/home/user/hyperaktiv_raw"
OUT = os.path.dirname(os.path.abspath(__file__))
pi = pd.read_csv(f"{RAW}/patient_info.csv", sep=";")

# ---------- actigraphy ----------
CK_W = np.array([106, 54, 58, 76, 230, 74, 67]) * 0.001  # offsets -4..+2

def cole_kripke(a):
    a = np.nan_to_num(a, nan=0.0)
    pad = np.pad(a, (4, 2))
    d = sum(CK_W[k] * pad[k:k + len(a)] for k in range(7))
    return d < 1  # True = sleep

def thresh_sleep(a):
    s = pd.Series(a).rolling(5, center=True, min_periods=1).mean().values
    return s < 40

def circ_mean_hours(h):
    h = np.asarray(h, float); h = h[~np.isnan(h)]
    if len(h) == 0: return np.nan
    ang = h / 24 * 2 * np.pi
    return (np.degrees(np.arctan2(np.sin(ang).mean(), np.cos(ang).mean())) / 15) % 24

def sleep_periods(sleep, valid, idx, scorer_name):
    """per night main sleep period; idx = DatetimeIndex 1-min"""
    rows = []
    days = pd.unique(idx.normalize())
    for d in days:
        t0 = d + pd.Timedelta(hours=18); t1 = d + pd.Timedelta(hours=36)
        m = (idx >= t0) & (idx < t1)
        if m.sum() < 18 * 60: continue
        if valid[m].mean() < 0.8: continue
        s = sleep[m] & valid[m]
        # bouts of sleep
        isl = np.r_[0, s.view(np.int8), 0]
        st = np.where(np.diff(isl) == 1)[0]; en = np.where(np.diff(isl) == -1)[0]
        if len(st) == 0: continue
        # merge bouts separated by <=60 min
        merged = [[st[0], en[0]]]
        for a, b in zip(st[1:], en[1:]):
            if a - merged[-1][1] <= 60: merged[-1][1] = b
            else: merged.append([a, b])
        best = max(merged, key=lambda x: x[1] - x[0])
        L = best[1] - best[0]
        if L < 180: continue
        on, off = best
        seg = s[on:off]
        tst = seg.sum()
        rows.append(dict(night=d, onset_h=on / 60 , offset_h=off / 60, mid_h=(on + off) / 120,
                         spt=L, tst=tst, se=tst / L * 100, waso=L - tst))
    return pd.DataFrame(rows)  # hours measured from 18:00

def rhythm(counts, valid, idx):
    x = pd.Series(np.where(valid, counts, np.nan), index=idx)
    hourly = x.resample("1h").mean()
    nh = hourly.notna().sum()
    xv = hourly.values; mu = np.nanmean(xv)
    hod = hourly.index.hour.values
    prof = np.array([np.nanmean(xv[hod == h]) for h in range(24)])
    num = nh * np.nansum((prof - mu) ** 2)
    den = 24 * np.nansum((xv - mu) ** 2)
    IS = num / den
    dif = np.diff(xv); ok = ~np.isnan(dif)
    IV = (nh * np.nansum(dif[ok] ** 2)) / ((nh - 1) * np.nansum((xv - mu) ** 2)) * (1.0)
    # IV correction: use number of valid successive pairs
    npair = ok.sum()
    IV = (nh * np.sum(dif[ok] ** 2)) / (npair * np.nansum((xv - mu) ** 2))
    # 24h minute profile
    mm = x.groupby(x.index.hour * 60 + x.index.minute).mean().reindex(range(1440)).interpolate(limit_direction="both").values
    def win(w):
        ext = np.r_[mm, mm[:w - 1]]
        cs = np.r_[0, np.cumsum(ext)]
        return (cs[w:] - cs[:-w])[:1440] / w
    m10w = win(600); l5w = win(300)
    M10 = m10w.max(); L5 = l5w.min()
    RA = (M10 - L5) / (M10 + L5)
    return dict(IS=IS, IV=IV, RA=RA, M10=M10, L5=L5,
                M10_onset_h=np.argmax(m10w) / 60, L5_onset_h=np.argmin(l5w) / 60), mm

def sri(sleep, valid, idx):
    s = pd.Series(sleep.astype(float), index=idx).where(pd.Series(valid, index=idx))
    sh = s.shift(-1440)
    ok = s.notna() & sh.notna()
    if ok.sum() < 1440: return np.nan
    return 200 * (s[ok] == sh[ok]).mean() - 100

rows, profiles, nightrows = [], {}, []
excl = []
for f in sorted(glob.glob(f"{RAW}/act/patient_activity_*.csv")):
    pid = int(os.path.basename(f).split("_")[-1].split(".")[0])
    a = pd.read_csv(f, sep=";")
    a["TIMESTAMP"] = pd.to_datetime(a["TIMESTAMP"], format="%m-%d-%Y %H:%M")
    a = a.drop_duplicates("TIMESTAMP").set_index("TIMESTAMP").sort_index()
    full = pd.date_range(a.index[0].ceil("D"), a.index[-1].floor("min"), freq="1min")
    c = a["ACTIVITY"].reindex(full).astype(float)
    miss = c.isna().values
    cnt = np.nan_to_num(c.values, nan=0.0)
    valid = ~miss.copy()
    # non-wear: zero runs >=120 min with midpoint in 09:00-21:00
    z = (cnt == 0) & valid
    zz = np.r_[0, z.view(np.int8), 0]
    st = np.where(np.diff(zz) == 1)[0]; en = np.where(np.diff(zz) == -1)[0]
    for s0, e0 in zip(st, en):
        if e0 - s0 >= 120:
            mid = full[(s0 + e0) // 2]
            if 9 <= mid.hour + mid.minute / 60 < 21: valid[s0:e0] = False
    # keep complete calendar days with >=80% valid; trim to whole days
    n_full = len(full) // 1440
    full = full[:n_full * 1440]; cnt = cnt[:n_full * 1440]; valid = valid[:n_full * 1440]
    dayvalid = valid.reshape(n_full, 1440).mean(1) >= 0.8
    keepmask = np.repeat(dayvalid, 1440)
    valid = valid & keepmask
    n_days = int(dayvalid.sum())
    rec = dict(ID=pid, n_days=n_days, pct_valid=valid.mean() * 100, nonwear_pct=(~valid).mean() * 100)
    if n_days < 5:
        excl.append((pid, f"act: only {n_days} valid days")); rows.append(rec); continue
    r, prof = rhythm(cnt, valid, full)
    rec.update(r); profiles[pid] = prof
    for name, scorer in (("ck", cole_kripke), ("thr", thresh_sleep)):
        sl = scorer(cnt)
        sp = sleep_periods(sl, valid, full, name)
        suffix = "" if name == "ck" else "_thr"
        rec[f"n_nights{suffix}"] = len(sp)
        if len(sp) >= 3:
            rec[f"mid_mean{suffix}"] = sp.mid_h.mean() + 18          # clock hours (can exceed 24)
            rec[f"mid_sd{suffix}"] = sp.mid_h.std(ddof=1)
            rec[f"onset_mean{suffix}"] = sp.onset_h.mean() + 18
            rec[f"offset_mean{suffix}"] = sp.offset_h.mean() + 18
            rec[f"onset_sd{suffix}"] = sp.onset_h.std(ddof=1)
            rec[f"tst{suffix}"] = sp.tst.mean() / 60
            rec[f"se{suffix}"] = sp.se.mean()
            rec[f"waso{suffix}"] = sp.waso.mean()
            if name == "ck":
                sp["ID"] = pid; nightrows.append(sp)
        else:
            if name == "ck": excl.append((pid, f"act: only {len(sp)} valid nights"))
        rec[f"sri{suffix}"] = sri(sl, valid, full)
    rows.append(rec)
act = pd.DataFrame(rows)
act.to_csv(f"{OUT}/features_actigraphy.csv", index=False)
pd.concat(nightrows).to_csv(f"{OUT}/nightly_sleep.csv", index=False)
np.save(f"{OUT}/profiles.npy", {k: v for k, v in profiles.items()}, allow_pickle=True)

# ---------- CPT ----------
c = pd.read_csv(f"{RAW}/CPT.csv", sep=";", encoding="utf-8-sig")
T = c[[f"Trial{i}" for i in range(1, 361)]].values; R = c[[f"Response{i}" for i in range(1, 361)]].values
cr = []
for i, pid in enumerate(c.ID.values):
    t, r = T[i], R[i]
    nonx = t != 0
    hit = nonx & (r >= 100) & (r <= 2000)
    ant = nonx & (r > 0) & (r < 100)
    late = nonx & (r > 2000)
    om = nonx & (r == -1)
    com = (~nonx) & (r > 0)
    rec = dict(ID=int(pid), n_trials=int((t >= 0).sum()), n_hits=int(hit.sum()),
               rt_mean=r[hit].mean() if hit.sum() else np.nan,
               rt_sd=r[hit].std(ddof=1) if hit.sum() > 2 else np.nan,
               omission_pct=om.sum() / nonx.sum() * 100, commission_pct=com.sum() / (~nonx).sum() * 100,
               n_anticip=int(ant.sum()), n_late=int(late.sum()))
    rec["rt_cv"] = rec["rt_sd"] / rec["rt_mean"]
    bsd = []
    for b in range(6):
        sl = slice(b * 60, (b + 1) * 60); h = hit[sl]
        bsd.append(r[sl][h].std(ddof=1) if h.sum() > 3 else np.nan)
        rec[f"rt_sd_b{b+1}"] = bsd[-1]
    rec["vig_decrement"] = bsd[5] - bsd[0]
    bm = [r[b*60:(b+1)*60][hit[b*60:(b+1)*60]].mean() for b in range(6)]
    rec["rt_slope_blocks"] = np.polyfit(np.arange(6), bm, 1)[0]
    cr.append(rec)
cpt = pd.DataFrame(cr)
cpt.loc[(cpt.n_trials < 300) | (cpt.n_hits < 100), ["rt_sd", "rt_cv", "omission_pct"]] = np.nan
cpt.to_csv(f"{OUT}/features_cpt.csv", index=False)

# ---------- heart rate ----------
hr = []
for f in sorted(glob.glob(f"{RAW}/hrv/patient_hr_*.csv")):
    pid = int(os.path.basename(f).split("_")[-1].split(".")[0])
    h = pd.read_csv(f, sep=";")
    h["TIMESTAMP"] = pd.to_datetime(h["TIMESTAMP"])
    rr = h["HRV"].values.astype(float); ts = h["TIMESTAMP"].values
    ok = (rr >= 300) & (rr < 1999.5)  # QC (deviation D1): RR==2000.0 exactly is a device dropout fill code
    prev = np.r_[np.nan, rr[:-1]]
    ok &= ~(np.abs(rr - prev) / prev > 0.2)
    d = pd.DataFrame({"t": h["TIMESTAMP"][ok].values, "rr": rr[ok]}).set_index("t")
    wins = []
    for t0, g in d.groupby(pd.Grouper(freq="5min")):
        if len(g) < 5: continue
        cov = g.rr.sum() / 300000
        if cov < 0.7: continue
        dd = np.diff(g.rr.values)
        if 60000 / g.rr.mean() < 40 or len(dd) < 4: continue
        wins.append((t0, 60000 / g.rr.mean(), np.sqrt(np.mean(dd ** 2))))
    rec = dict(ID=pid, n_win=len(wins), hrv_hours=(h.TIMESTAMP.iloc[-1] - h.TIMESTAMP.iloc[0]).total_seconds() / 3600)
    if len(wins) >= 12:
        w = pd.DataFrame(wins, columns=["t", "hr", "rmssd"])
        rec.update(rest_hr=np.percentile(w.hr, 10), median_hr=w.hr.median(), rmssd_med=w.rmssd.median())
        nt = w[(w.t.dt.hour >= 0) & (w.t.dt.hour < 6)]
        if len(nt) >= 6: rec.update(night_hr=nt.hr.mean(), night_rmssd=nt.rmssd.median())
    else:
        excl.append((pid, f"hr: only {len(wins)} valid windows"))
    hr.append(rec)
pd.DataFrame(hr).to_csv(f"{OUT}/features_hr.csv", index=False)
pd.DataFrame(excl, columns=["ID", "reason"]).to_csv(f"{OUT}/exclusions.csv", index=False)
print("act", len(act), "valid", act.mid_sd.notna().sum() if "mid_sd" in act else 0, "cpt", cpt.rt_sd.notna().sum(),
      "hr", pd.DataFrame(hr).rest_hr.notna().sum()); print(excl)
