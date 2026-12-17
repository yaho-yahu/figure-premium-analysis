"""
최종 덱을 "HTML 파일 하나"로 묶기 → dist/final-deck-single.html
==========================================================
수업 업로드 사이트(Deck Showcase) 조건에 맞추려고 만든 스크립트.
- 단일 HTML, 4,000,000바이트 이하: CSS·JS·이미지·영상을 모두 파일 안에 넣음(data URI)
- 영상은 그대로 넣으면 8MB가 넘어서 해상도·화질을 낮춰 다시 압축 (PyAV 사용, ffmpeg 설치 불필요)
- 계산기(iframe)는 srcdoc 으로 넣고, 처음 탭을 '크레인'으로 (원본은 주소 #crane 으로 정함)
- 외부 CDN 라이브러리(anime.js, qrcode.js)는 tools/vendor/ 에 받아 둔 사본을 넣음
- 원본 덱(site/final-deck/)은 건드리지 않음

사용: python tools/build_single.py
"""
import base64
import html
import re
import sys
from fractions import Fraction
from pathlib import Path

import av

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "site/final-deck"
OUT_DIR = ROOT / "dist"
CACHE = OUT_DIR / "cache"
LIMIT = 4_000_000

# 영상별 압축 설정: (가로 픽셀, crf(클수록 작고 흐림), 초당 프레임 줄이기 배수)
VIDEO_SETTINGS = {
    "opening.mp4": (960, 27, 1),     # 16초 오프닝: 효과음 포함, 540p
    "kuji_draw.mp4": (960, 28, 2),   # manim 60fps → 30fps, 540p, 소리 없음 (5.9초라 화질을 조금 높여도 작음)
}


def reencode(src: Path, dst: Path, width: int, crf: int, step: int) -> Path:
    """영상을 작게 다시 압축 (H.264 + AAC 64kbps). 이미 만들어 둔 게 있으면 재사용"""
    if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime:
        return dst
    inp = av.open(str(src))
    vin = inp.streams.video[0]
    fps = Fraction(vin.average_rate) / step
    height = round(vin.height * width / vin.width / 2) * 2
    out = av.open(str(dst), "w", options={"movflags": "+faststart"})
    vout = out.add_stream("libx264", rate=fps)
    vout.width, vout.height, vout.pix_fmt = width, height, "yuv420p"
    vout.options = {"crf": str(crf), "preset": "slow", "profile": "main"}
    vout.codec_context.time_base = 1 / fps
    ain = inp.streams.audio[0] if inp.streams.audio else None
    aout = resampler = None
    if ain is not None:
        aout = out.add_stream("aac", rate=48000)
        aout.layout = "stereo"
        aout.bit_rate = 64000
        resampler = av.AudioResampler(format="fltp", layout="stereo", rate=48000, frame_size=1024)
    vi = ai = 0       # 새로 매기는 시간 도장(pts)
    seen = 0
    streams = [vin] + ([ain] if ain is not None else [])
    for packet in inp.demux(*streams):
        for frame in packet.decode():
            if packet.stream.type == "video":
                seen += 1
                if (seen - 1) % step:
                    continue          # 프레임 건너뛰기 (60fps → 30fps)
                f = frame.reformat(width=width, height=height, format="yuv420p")
                f.pts, f.time_base = vi, vout.codec_context.time_base
                vi += 1
                out.mux(vout.encode(f))
            else:
                for rf in resampler.resample(frame):
                    rf.pts, rf.time_base = ai, Fraction(1, 48000)
                    ai += rf.samples
                    out.mux(aout.encode(rf))
    out.mux(vout.encode())
    if aout is not None:
        for rf in resampler.resample(None):
            rf.pts, rf.time_base = ai, Fraction(1, 48000)
            ai += rf.samples
            out.mux(aout.encode(rf))
        out.mux(aout.encode())
    out.close()
    inp.close()
    return dst


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def script_tag(code: str) -> str:
    # 스크립트 안에 '</script' 가 있으면 HTML이 거기서 끊기므로 막아 둠
    return "<script>\n" + code.replace("</script", "<\\/script") + "\n</script>"


def main():
    OUT_DIR.mkdir(exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    s = (DECK / "index.html").read_text(encoding="utf-8")

    # 1) 스타일시트 → <style>
    for href, path in [("../assets/css/deck.css", ROOT / "site/assets/css/deck.css"),
                       ("assets/css/final.css", DECK / "assets/css/final.css")]:
        tag = f'<link rel="stylesheet" href="{href}">'
        assert tag in s, tag
        s = s.replace(tag, "<style>\n" + path.read_text(encoding="utf-8") + "\n</style>")

    # 2) 이미지 → data URI
    for rel in sorted(set(re.findall(r'src="((?:\.\./)?assets/img/[^"]+)"', s))):   # 공용(../assets) + 덱 전용(assets) 이미지
        s = s.replace(f'src="{rel}"', f'src="{data_uri((DECK / rel).resolve(), "image/jpeg")}"')

    # 3) 영상 → 다시 압축 후 data URI
    for name, (w, crf, step) in VIDEO_SETTINGS.items():
        small = reencode(DECK / "assets/media" / name, CACHE / name, w, crf, step)
        print(f"영상 {name}: {(DECK / 'assets/media' / name).stat().st_size:,} → {small.stat().st_size:,} 바이트")
        s = s.replace(f'src="assets/media/{name}"', f'src="{data_uri(small, "video/mp4")}"')

    # 4) 계산기 iframe → srcdoc (처음 탭 = 크레인)
    calc = (DECK / "calculator/index.html").read_text(encoding="utf-8")
    old = 'const h = location.hash.slice(1);'
    assert old in calc, "계산기의 탭 선택 코드가 바뀜 → build_single.py 수정 필요"
    calc = calc.replace(old, 'const h = location.hash.slice(1) || "scale"; /* 덱 안에서는 스케일·넨도 탭부터 (같은 줄에 show() 호출이 있어 // 주석 금지) */')
    tag = '<iframe src="calculator/index.html#scale" title="살까 말까 계산기" loading="lazy"></iframe>'
    assert tag in s, tag
    s = s.replace(tag, f'<iframe srcdoc="{html.escape(calc, quote=True)}" title="살까 말까 계산기"></iframe>')

    # 5) 스크립트 → 인라인 (CDN 라이브러리는 tools/vendor 사본)
    scripts = [
        ('<script src="https://cdnjs.cloudflare.com/ajax/libs/animejs/3.2.2/anime.min.js"></script>', ROOT / "tools/vendor/anime.min.js"),
        ('<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>', ROOT / "tools/vendor/qrcode.min.js"),
        ('<script src="assets/js/data.js"></script>', DECK / "assets/js/data.js"),
        ('<script src="assets/js/final.js"></script>', DECK / "assets/js/final.js"),
    ]
    for tag, path in scripts:
        assert tag in s, tag
        s = s.replace(tag, script_tag(path.read_text(encoding="utf-8")))

    # 6) 남은 로컬 참조가 없는지 확인 (https 글꼴 링크와 data URI만 허용)
    left = [m for m in re.findall(r'(?:src|href)="([^"]+)"', s)
            if not m.startswith(("data:", "https://", "#", "http://"))]
    assert not left, f"로컬 파일 참조가 남아 있음: {left}"

    out = OUT_DIR / "final-deck-single.html"
    out.write_text(s, encoding="utf-8")
    size = out.stat().st_size
    print(f"결과: {out} · {size:,} 바이트 ({'OK' if size <= LIMIT else '초과!'} / 한도 {LIMIT:,})")
    if size > LIMIT:
        sys.exit(1)


if __name__ == "__main__":
    main()
