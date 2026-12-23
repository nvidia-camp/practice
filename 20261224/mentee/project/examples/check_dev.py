import sys
import cv2
import numpy as np
import pandas as pd
import langchain, langgraph
from fastapi import FastAPI

# 2행 3열 RGB/BGR 배열을 Gray로 변환
image = np.zeros((2, 3, 3), dtype=np.uint8)
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
app = FastAPI()
print(sys.version.split()[0])
print(gray.shape, pd.DataFrame({"x": [1, 2]}).shape)
print(type(app).__name__)
