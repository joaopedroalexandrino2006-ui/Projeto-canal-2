import sys;sys.path.insert(0,'src')
import cv2,numpy as np
from panels import *
def raw(k):p,a,b,c,d=box(k);return cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS]
def sp(n,d='assets'):
    i=cv2.imread(f'{d}/{n}.png',-1);a=i[...,3:]/255.;return (i[...,:3]*a+np.array([60,200,60])*(1-a)).astype(np.uint8)
def cell(i,t,b=(0,0,1,1),S=640):
    h,w=i.shape[:2];i=i[int(b[1]*h):int(b[3]*h),int(b[0]*w):int(b[2]*w)];k=min(S/i.shape[1],S/i.shape[0]);i=cv2.resize(i,None,fx=k,fy=k,interpolation=3)
    for j in range(1,10):cv2.line(i,(int(j*i.shape[1]/10),0),(int(j*i.shape[1]/10),9999),(200,80,200),1);cv2.line(i,(0,int(j*i.shape[0]/10)),(9999,int(j*i.shape[0]/10)),(200,80,200),1)
    c=np.zeros((S+24,S+4,3),np.uint8);c[:min(S,i.shape[0]),:min(S,i.shape[1])]=i[:S,:S];cv2.putText(c,t,(4,S+18),0,.6,(0,255,0),2);return c
def sheet(o,C,n):
    while len(C)%n:C.append(np.zeros_like(C[0]))
    cv2.imwrite(o,np.vstack([np.hstack(C[r:r+n]) for r in range(0,len(C),n)]))
