from pathlib import Path
import sys, json, importlib.metadata as md
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from deployment_support import check_device, device_name
import torch, cv2, numpy as np, pandas, fastapi, langchain, langgraph, psycopg
from sentence_transformers import SentenceTransformer, CrossEncoder
device=check_device(device_name())
# Real tensor calculation and OpenCV operation (not model inference).
y=(torch.tensor([1.,2.],device=device)*2).cpu().tolist()
im=np.zeros((2,3,3),dtype=np.uint8)
gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
assert sys.version_info[:2]==(3,13) and y==[2.,4.] and gray.shape==(2,3)
print(json.dumps({"python":sys.version.split()[0],"device":device,"torch":torch.__version__,
    "cuda_build":torch.version.cuda,"tensor":y,"opencv_gray_shape":list(gray.shape),
    "packages":{k:md.version(k) for k in ["fastapi","langchain","langgraph","sentence-transformers","psycopg","pandas"]}},indent=2))
