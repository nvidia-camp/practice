"""직접 생성한 테스트 배열 또는 로컬 예제 픽셀을 DICOM SC로 포장합니다."""
import hashlib
from pathlib import Path


def write_sc(path, pixels, *, synthetic):
    """영상은 단일 프레임 256×256, 비압축 Little Endian uint16입니다."""
    import numpy as np
    from pydicom.dataset import FileDataset, FileMetaDataset
    from pydicom.uid import ExplicitVRLittleEndian, SecondaryCaptureImageStorage, generate_uid

    # 배열 크기와 정수 범위를 먼저 확인하면 잘못된 파일도 영상처럼 보이는 오류를 피할 수 있습니다.
    if pixels.shape != (256, 256) or pixels.dtype != np.dtype("<u2"):
        raise ValueError("256 × 256 배열과 <u2 자료형을 확인하세요.")
    path = Path(path)
    if path.exists():
        raise FileExistsError("새 경로에만 저장합니다.")
    raw = pixels.tobytes(order="C")
    meta = FileMetaDataset()
    meta.MediaStorageSOPClassUID = SecondaryCaptureImageStorage
    # 배포용 합성 데이터의 식별자는 고정합니다. 로컬 변환은 새 식별자를 발급합니다.
    def uid(part):
        if synthetic:
            return generate_uid(entropy_srcs=["day01.demo.v3", part, hashlib.sha256(raw).hexdigest()])
        return generate_uid()
    meta.MediaStorageSOPInstanceUID = uid("instance")
    meta.TransferSyntaxUID = ExplicitVRLittleEndian
    ds = FileDataset(str(path), {}, file_meta=meta, preamble=b"\0" * 128)
    ds.SOPClassUID = meta.MediaStorageSOPClassUID
    ds.SOPInstanceUID = meta.MediaStorageSOPInstanceUID
    ds.StudyInstanceUID, ds.SeriesInstanceUID = uid("study"), uid("series")
    ds.PatientName = ds.PatientID = ds.PatientSex = ds.PatientBirthDate = ""
    ds.ReferringPhysicianName = ds.AccessionNumber = ds.StudyID = ""
    ds.StudyDate = ds.StudyTime = ""
    ds.SeriesNumber = ds.InstanceNumber = 1
    ds.Modality, ds.ConversionType = "OT", "SYN" if synthetic else "WSD"
    ds.ImageType = ["DERIVED", "SECONDARY"]
    ds.SeriesDescription = "Teaching test pattern" if synthetic else "Local teaching conversion"
    # MONOCHROME2에서 큰 값이 더 밝게 보입니다. 크기 단위나 HU를 임의로 지정하지 않습니다.
    ds.Rows, ds.Columns = pixels.shape
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.SamplesPerPixel = 1
    ds.BitsAllocated = ds.BitsStored = 16
    ds.HighBit = 15
    ds.PixelRepresentation = 0
    ds.PixelData = raw
    ds.save_as(path, enforce_file_format=True)
    import pydicom
    restored = pydicom.dcmread(path)
    if not np.array_equal(restored.pixel_array, pixels):
        raise ValueError("변환 전후 픽셀이 다릅니다.")
    return restored
