"""33~35쪽 선택 시연. 새 결과 폴더에서 확인하고 원천은 읽기만 합니다."""
from pathlib import Path
import sys
import argparse
import csv
import gzip
import io

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from common.support import sample, EXPLORE_OUTPUT, run_folder, digest
from common.teaching_sc import write_sc


def example_path(name):
    # asfileobj=False이면 경로만 얻습니다. 압축을 푸는 시점을 직접 정할 수 있습니다.
    from matplotlib import cbook
    src = Path(cbook.get_sample_data(name, asfileobj=False))
    if not src.is_file():
        raise FileNotFoundError(f"{name}이 없는 Matplotlib 버전입니다. signal 또는 phantom 모드를 사용하세요.")
    print("설치된 패키지에서 읽음", src.name, digest(src.read_bytes()))
    return src


def preview(mode, folder):
    if mode == "diabetes":
        from sklearn.datasets import load_diabetes

        # 기본값은 표준화된 입력입니다. 측정값 형태로 관찰하기 위해 scaled=False를 지정합니다.
        table = load_diabetes(scaled=False)
        path = folder / "diabetes_measurements.csv"
        with path.open("x", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow([*table.feature_names, "target"])
            # 같은 위치의 10개 입력과 1개 목표를 묶습니다. 목표는 연속값입니다.
            writer.writerows([*row, target] for row, target in zip(table.data.tolist(), table.target.tolist()))
        print("개인 실습용 CSV", table.data.shape, "target", table.target.shape, digest(path.read_bytes()))
    elif mode in ("signal", "eeg"):
        from matplotlib import pyplot as plt
        synthetic = mode == "signal"
        src = sample("signal")[0] if synthetic else example_path("eeg.dat")
        # <f8은 리틀 엔디언 8바이트 실수입니다. 한 시점의 채널 4개가 나란히 기록됩니다.
        raw = np.fromfile(src, dtype="<f8")
        if raw.size != 800 * 4:
            raise ValueError("800시점 × 4채널 크기를 확인하세요.")
        signal = raw.reshape(800, 4)
        print(mode, signal.shape, "첫 시점", signal[0])
        print("합성 신호 80 Hz" if synthetic else "EEG 예제 시간축 10초, 물리 단위 미확인")
        fig, ax = plt.subplots()
        ax.plot(np.arange(800) / 80, signal[:, 0])
        ax.set(xlabel="Time (s)", ylabel="Sample value",
               title="Synthetic signal / CH1" if synthetic else "Local EEG example / CH1")
        fig.savefig(folder / f"{mode}.png")
        plt.close(fig)
    elif mode in ("phantom", "sc", "mri", "dicom"):
        from matplotlib import pyplot as plt
        local = mode in ("mri", "dicom")
        src = example_path("s1045.ima.gz") if local else sample("phantom")[0]
        raw = gzip.decompress(src.read_bytes())
        if len(raw) != 256 * 256 * 2:
            raise ValueError("비압축 픽셀 크기를 확인하세요.")
        # 16비트 픽셀 65,536개를 2차원으로 복원합니다. 표시 밝기만 바꿔야 값 비교가 가능합니다.
        pixels = np.frombuffer(raw, dtype="<u2").reshape(256, 256)
        if mode in ("sc", "dicom"):
            import pydicom
            # sc는 제공 합성본을 읽습니다. dicom은 설치된 MRI로 수강생 PC에서만 새 파일을 만듭니다.
            if local:
                ds = write_sc(folder / "local_mri_sc.dcm", pixels, synthetic=False)
            else:
                ds = pydicom.dcmread(sample("dicom")[0])
            if ds.PixelData != raw or not np.array_equal(ds.pixel_array, pixels):
                raise ValueError("원천 픽셀과 DICOM Pixel Data가 다릅니다.")
            print("픽셀 일치", len(raw), "bytes", ds.Modality, ds.Rows, ds.Columns, ds.BitsAllocated)
        print(mode, pixels.shape, pixels.dtype, "중앙 픽셀 [128, 128]", pixels[128, 128])
        plt.imsave(folder / f"{mode}.png", pixels, cmap="gray")
    elif mode == "excel":
        import pandas as pd
        with pd.ExcelFile(sample("xlsx")[0]) as book:
            print(book.sheet_names)
            print(book.parse(book.sheet_names[0]).head().to_string(index=False))
    elif mode == "pdf":
        import fitz
        with fitz.open(sample("pdf")[0]) as doc:
            print("pages", len(doc), "first text", doc[0].get_text()[:500])
            doc[0].get_pixmap().save(folder / "pdf_page1.png")
    else:
        import cv2
        # frame은 0부터 시작합니다. 영상의 시각은 frame / FPS로 계산합니다.
        rows = list(csv.DictReader(io.StringIO(sample("motion")[0].read_text(encoding="utf-8"))))
        cap = cv2.VideoCapture(str(sample("video")[0]))
        try:
            fps = cap.get(cv2.CAP_PROP_FPS)
            if abs(fps - 24) > 1e-4 or len(rows) != 192:
                raise ValueError("시연용 MP4와 위치 표를 확인하세요.")
            for i, row in enumerate(rows):
                ok, image = cap.read()
                if not ok or int(row["frame"]) != i or abs(float(row["time_s"]) - i / fps) > 1e-6:
                    raise ValueError(f"위치 표와 영상의 프레임 {i}를 대조하세요.")
                if i in (0, 12, 24, 96, 191):
                    # 설계상 중심은 주황색 공 안에 위치합니다. OpenCV의 채널 순서는 BGR입니다.
                    x, y = [round(float(row[k])) for k in ("x_px", "y_px")]
                    b, g, r = (int(v) for v in image[y, x])
                    if not (r > g > b):
                        raise ValueError("공의 위치와 BGR 순서를 확인하세요.")
                    print(i, round(i / fps, 3), "s", x, y, "BGR", b, g, r)
                    cv2.imencode(".png", image)[1].tofile(str(folder / f"frame_{i:03}.png"))
            if cap.read()[0]:
                raise ValueError("위치 표보다 영상이 깁니다.")
            print("FPS", fps, "frames", len(rows), "seconds", len(rows) / fps)
        finally:
            cap.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("format", choices=["signal", "phantom", "sc", "eeg", "mri", "dicom", "diabetes", "excel", "pdf", "video"])
    mode = parser.parse_args().format
    if mode in ("eeg", "mri", "dicom", "diabetes"):
        print("설치된 패키지의 선택 실습입니다. 원천과 변환 결과는 개인 PC에서 확인하고 제출·공유에서 제외하세요.")
    folder = run_folder(EXPLORE_OUTPUT, "view_")
    try:
        preview(mode, folder)
    except ImportError as err:
        raise SystemExit(f"선택 패키지 확인 필요 ({err}). python -m pip install -r ../requirements_optional.txt") from None
    except FileNotFoundError as err:
        raise SystemExit(f"예제 파일을 확인하세요. {err}") from None
    print("출력 폴더", folder)


if __name__ == "__main__":
    main()
