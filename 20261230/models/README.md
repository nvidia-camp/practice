# 12월 28·29일 모델 인계

[모델 구조와 실측 결과](architecture.html)

세 난이도 모두 같은 프로젝트 가중치로 시작합니다. 12월 30일의 과제 난이도가 바뀌어도 표와 사진의 기본 입력과 가중치는 같습니다. 학습한 실험 폴더와 입력 명세를 한 묶음으로 유지하세요.

| 업무 | 기본 폴더 | 비교용 폴더 | 확인할 정보 |
|---|---|---|---|
| 표 분류 | `completed/table` · MyNet_B | `table/난이도` · ML 또는 DNN | 특성 16개의 이름과 순서, 7개 품종 순서, 훈련 통계 |
| 사진 분류 | `completed/image` · MyCNN_v4 | `image` · ResNet18 head | 10개 범주 순서, 평가 변환, 기준 사진과 응답 |
| 전력 예측 | 선택한 난이도 안의 `run4` | 같은 난이도의 `weights` | 28일, 요일 특성 순서, 다음 날짜, GWh |

`completed/table`과 `completed/image`는 각각 Day 06과 Day 07의 Basic 프로젝트 결과입니다. 표 모델은 3,399개, 사진 모델은 47,578개의 학습 파라미터를 사용합니다. 기준 입력으로 표는 CALI(0.805010), 사진은 Lion(0.338362)을 출력합니다. `completed/table/residual_test.csv`와 `completed/image/test.json`을 확인하세요. 원본 분할에서 시험 정답 수는 표가 2,485/2,709건, 사진이 145/400장입니다. 사진 분류기를 비교용 head로 바꾸면 시험 400장 중 386장을 맞힙니다.

## 모델 교체

선택한 난이도에서 `python assets.py`로 파일 지문과 기준 입력을 확인합니다. 6교시 문항을 완성하면 `python ai_core.py`로 추론하고 `python test_work.py 6`으로 검증합니다.

- 표는 `connect_project.py`, 사진은 `connect_cnn.py`를 사용합니다. 옵션과 경로 예시는 각 `guides/06_이전_모델_복원.md`를 확인하세요.
- `--bundled --save`는 동봉 프로젝트, `--legacy --save`는 이전 비교 모델, `--reset`은 해당 업무의 로컬 연결 해제입니다. 연결 후에는 서버를 재시작합니다.
- 사진 분류기는 Chelsea에 대해 기본 모델이 Lion, 비교 모델이 Cat을 반환합니다. 같은 기준 입력에 인계 명세와 같은 응답이 나오는지부터 확인하세요.
- 자신의 실행 자료는 한 폴더 단위로 연결합니다. 이전 모델과 새 명세를 섞지 마세요. 파일 지문은 파일의 일치 여부만 알려주므로 출처도 확인합니다.

# 수업 자료와 출처

- 독일 전력 소비량은 Open Power System Data를 jenfly 저장소에서 일 단위로 정리한 자료를 바탕으로 날짜와 Consumption만 추출해 GWh 소수점 셋째 자리로 반올림했습니다. 2006~2017년 4,383일입니다. https://github.com/jenfly/opsd 및 https://open-power-system-data.org/ 및 https://www.dataquest.io/blog/tutorial-time-series-analysis-with-pandas/
- Dry Bean은 Murat KOKLU와 Ilker Ali OZKAN(2020)의 UCI 자료입니다. [DOI 10.24432/C50S4B](https://doi.org/10.24432/C50S4B) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 12/28의 훈련 분할에서 한 행을 골라 정답과 행 번호를 제외하고 JSON으로 변환했습니다. 수업용 인계 명세의 purpose와 training_approved 표시를 유지했습니다.
- 고양이 사진은 수업 공통 chelsea.png, scikit-image data.chelsea, Stéfan van der Walt. https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.chelsea
- 표 분류 기본 모델은 12/28 Basic에서 학습한 MyNet_B입니다. 비교용 ML·DNN은 각 난이도의 인계 자료입니다.
- 동물 사진 10종 2,000장으로 12/29에 학습한 Basic MyCNN_v4가 기본 모델입니다. 비교용 ResNet18 head는 6회차 모델입니다. 원본 사진과 개별 저작자 정보는 12/29 실습의 common/data/sources.csv에서 확인하세요. 이 ZIP은 통신용 Chelsea 사진을 사용합니다.
- 강의 예제의 측정 기록은 weights/scores.json에 있습니다. RTX 5080 Laptop GPU, PyTorch 2.15.0+cu132, 배치 128, 20회, 시드 42, 32차원, 검증 731일 기준입니다. 모델 초기화와 데이터 로딩을 제외한 학습·검증 루프 시간을 표시합니다. 첫 CUDA 초기화 비용이 섞이므로 처리량 벤치마크로 해석하지 마세요.

## 강의 연결 문서

- [AirPassengers](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/AirPassengers.html)
- [독일 전력 데이터](https://github.com/jenfly/opsd)
- [Open Power System Data](https://open-power-system-data.org/)
- [RNN](https://docs.pytorch.org/docs/stable/generated/torch.nn.RNN.html)
- [LSTM](https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTM.html)
- [TransformerEncoderLayer](https://docs.pytorch.org/docs/stable/generated/torch.nn.TransformerEncoderLayer.html)
- [MultiheadAttention](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html)
- [모델 저장·복원](https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html)
- [FastAPI 수명 주기](https://fastapi.tiangolo.com/advanced/lifespan/)
- [LangChain 도구](https://docs.langchain.com/oss/python/langchain/tools)
- [MCP 도구](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)
- [MCP 초기화](https://modelcontextprotocol.io/specification/2025-06-18/basic/lifecycle)
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762)
- [UCI Dry Bean](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset)
- [Chelsea](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.chelsea)
