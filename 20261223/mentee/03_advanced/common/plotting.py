"""모든 그래프는 실제 파일/실제 DB/실제 모델 결과로 Matplotlib에서 생성한다."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

def _save(fig,path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    fig.tight_layout();fig.savefig(path,dpi=135,bbox_inches='tight');plt.close(fig)

def plot_counts(path,counts,title='Verified input counts (files only)'):
    fig,ax=plt.subplots(figsize=(8,4));labels=list(counts); vals=list(counts.values())
    b=ax.barh(labels,vals);ax.bar_label(b,padding=3);ax.set_xlim(0,max(vals+[1])*1.18);ax.set_title(title);ax.set_xlabel('Rows / records');_save(fig,path)

def plot_loading(path,stats,title='Actual PostgreSQL load'):
    fig,ax=plt.subplots(figsize=(8,4));names=list(stats);v=[stats[t]['inserted'] for t in names];s=[stats[t]['skipped'] for t in names]
    ax.barh(names,v,label='Inserted');ax.barh(names,s,left=v,label='Skipped');ax.legend();ax.set_title(title);_save(fig,path)

def plot_incremental(path,data,actual=False):
    fig,ax=plt.subplots(figsize=(7,3.7));names=['1 PDF','2 Add','3 Repeat'];x=np.arange(3)
    new=[r['inserted' if actual else 'insert_candidate'] for r in data];skip=[r['skipped' if actual else 'skip_candidate'] for r in data]
    ax.bar(x,new,label='New');ax.bar(x,skip,bottom=new,label='Skip');ax.set_xticks(x,names);ax.set_ylabel('Chunk keys');ax.legend();ax.set_title('Actual TEMP table DML' if actual else 'Input key plan (not DB results)');_save(fig,path)

def plot_vectors(path,x):
    fig,ax=plt.subplots(figsize=(8,3.7));ax.plot(x[0],linewidth=.9,label='Actual E5 vector 1');ax.set_xlabel('Dimension index');ax.set_ylabel('Float32');ax.legend();ax.set_title('Actual E5 embedding');_save(fig,path)

def plot_search(path,hits):
    fig,ax=plt.subplots(figsize=(7,3.5));ax.barh([str(h['rank'])+' '+h['source_file'] for h in hits],[h['distance'] for h in hits]);ax.invert_yaxis();ax.set_xlabel('Cosine distance (lower is closer)');ax.set_title('Actual pgvector search');_save(fig,path)
