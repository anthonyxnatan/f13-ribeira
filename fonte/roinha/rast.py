import numpy as np
def rast(uv,tri,at,N):
    o=np.full((N,N,at.shape[1]),np.nan,np.float32)
    for t in range(len(tri)):
        a,b,c=tri[t]; x0,y0=uv[a]*N; x1,y1=uv[b]*N; x2,y2=uv[c]*N; d=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(d)<1e-9: continue
        for y in range(max(0,int(min(y0,y1,y2)-1)),min(N,int(max(y0,y1,y2)+2))):
            for x in range(max(0,int(min(x0,x1,x2)-1)),min(N,int(max(x0,x1,x2)+2))):
                px,py=x+.5,y+.5; l=((y1-y2)*(px-x2)+(x2-x1)*(py-y2))/d; m=((y2-y0)*(px-x2)+(x0-x2)*(py-y2))/d; n=1-l-m
                if l>-.02 and m>-.02 and n>-.02: o[y,x]=l*at[a]+m*at[b]+n*at[c]
    return o
