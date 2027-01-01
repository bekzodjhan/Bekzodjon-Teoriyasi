"""BZT-P against other compressors on the repository's real data, same error bound.

Every row is decoded and checked. Non-finite samples are removed for all codecs
alike, because not all of them accept NaN. Single thread.
"""
import io
import json
import lzma
import pathlib
import sys
import time

import h5py
import hdf5plugin
import numpy as np
import zfpy
import zstandard

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bztp.codec import decode, encode          # noqa: E402
from bztx import container                     # noqa: E402


def sz3(x, eb):
    f = io.BytesIO()
    t = time.perf_counter()
    with h5py.File(f, "w") as h:
        d = h.create_dataset("x", data=x, chunks=(x.size,), **hdf5plugin.SZ3(absolute=eb))
        h.flush()
        size = d.id.get_storage_size()
    te = time.perf_counter() - t
    t = time.perf_counter()
    with h5py.File(f, "r") as h:
        y = h["x"][:]
    return size, y, te, time.perf_counter() - t


def timed(enc, dec, x):
    t = time.perf_counter()
    b = enc(x)
    te = time.perf_counter() - t
    t = time.perf_counter()
    y = dec(b)
    return len(b), y, te, time.perf_counter() - t


def zfp(x, eb):
    return timed(lambda v: zfpy.compress_numpy(v, tolerance=eb), zfpy.decompress_numpy, x)


def zfp_tuned(x, eb):
    """Give ZFP the largest tolerance whose real error still fits the bound."""
    mult = 1.0
    for m in (2, 4, 8, 16, 32):
        if np.abs(zfp(x, eb * m)[1] - x).max() <= eb:
            mult = m
    return zfp(x, eb * mult)


def bzt2l(x, eb):
    tol = eb / np.ptp(x)
    return timed(lambda v: container.encode_object({"x": v}, tol, backend="lzma6"),
                 lambda b: container.decode_object(b)[0]["x"], x)


def bztp(backend):
    return lambda x, eb: timed(lambda v: encode(v, eb / np.ptp(v), backend=backend),
                               decode, x)


def shuffled(x):
    return x.view(np.uint8).reshape(-1, 8).T.tobytes()


def unshuffled(b):
    return np.frombuffer(b, np.uint8).reshape(8, -1).T.copy().view(np.float64).ravel()


LOSSY = {"BZT-P lzma": bztp("lzma"), "BZT-P zstd": bztp("zstd"), "BZT-2L": bzt2l,
         "SZ3": sz3, "ZFP": zfp, "ZFP tuned": zfp_tuned}
ZC, ZD = zstandard.ZstdCompressor(level=19), zstandard.ZstdDecompressor()
LOSSLESS = {
    "BZT-P lzma": (lambda v: encode(v, 0, backend="lzma"), decode),
    "BZT-P zstd": (lambda v: encode(v, 0, backend="zstd"), decode),
    "shuffle+zstd19": (lambda v: ZC.compress(shuffled(v)),
                       lambda b: unshuffled(ZD.decompress(b))),
    "shuffle+lzma": (lambda v: lzma.compress(shuffled(v)),
                     lambda b: unshuffled(lzma.decompress(b))),
    "ZFP reversible": (zfpy.compress_numpy, zfpy.decompress_numpy),
}


def datasets():
    files = sorted((ROOT / "data/orbital").glob("*.npz")) + [ROOT / "data/omni2_2015_2024.npz"]
    for f in files:
        z = np.load(f)
        ch = {k: z[k][np.isfinite(z[k])].astype(np.float64) for k in z.files
              if z[k].dtype.kind == "f" and z[k].ndim == 1}
        yield f.stem, ch


def main():
    rows = []
    for name, ch in datasets():
        raw = sum(v.nbytes for v in ch.values())
        for tol in (1e-2, 1e-4, 1e-6, 0.0):
            codecs = LOSSY if tol else LOSSLESS
            for codec, fn in codecs.items():
                size = te = td = 0.0
                worst, ok = 0.0, True
                try:
                    for x in ch.values():
                        eb = tol * np.ptp(x)
                        s, y, a, b = fn(x, eb) if tol else timed(fn[0], fn[1], x)
                        size, te, td = size + s, te + a, td + b
                        if tol:
                            worst = max(worst, float(np.abs(y - x).max() / eb))
                        else:
                            ok &= np.array_equal(x.view(np.int64), y.view(np.int64))
                    ok &= worst <= 1.0
                    rows.append(dict(data=name, tol=tol, codec=codec, raw=raw, size=int(size),
                                     enc_s=te, dec_s=td, max_err_over_bound=worst, ok=bool(ok)))
                except Exception as e:                    # recorded, never hidden
                    rows.append(dict(data=name, tol=tol, codec=codec, error=repr(e)[:150]))
    out = ROOT / "bztp/results.json"
    out.write_text(json.dumps(rows, indent=1))
    summary = ["| tol | codec | ratio (all data) | enc MB/s | dec MB/s | bound kept |",
               "|---|---|---|---|---|---|"]
    for tol in (1e-2, 1e-4, 1e-6, 0.0):
        for codec in (LOSSY if tol else LOSSLESS):
            r = [w for w in rows if w["tol"] == tol and w["codec"] == codec]
            good = [w for w in r if "size" in w]
            if len(good) != len(r):
                summary.append(f"| {tol:g} | {codec} | failed on {len(r)-len(good)} sets | | | |")
                continue
            raw = sum(w["raw"] for w in good)
            summary.append(
                f"| {tol:g} | {codec} | {raw / sum(w['size'] for w in good):.2f} "
                f"| {raw / 1e6 / sum(w['enc_s'] for w in good):.1f} "
                f"| {raw / 1e6 / sum(w['dec_s'] for w in good):.1f} "
                f"| {'yes' if all(w['ok'] for w in good) else 'NO'} |")
    (ROOT / "bztp/RESULTS.md").write_text("\n".join(summary) + "\n")
    print("\n".join(summary))
    print("\nper-dataset ratio at tol=1e-4")
    for name, _ in datasets():
        print(name, {w["codec"]: round(w["raw"] / w["size"], 1) for w in rows
                     if w["data"] == name and w["tol"] == 1e-4 and "size" in w})
    print([w for w in rows if "error" in w or not w.get("ok", True)][:6])


if __name__ == "__main__":
    main()
