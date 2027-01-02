"""TimesFM 2.5 daily and monthly LoRA. Run from a directory with daily.csv and monthly.csv."""
import os,sys,math
os.environ.update(HF_HUB_OFFLINE='1',OMP_NUM_THREADS='4',OPENBLAS_NUM_THREADS='1')
from pathlib import Path
import numpy as np,pandas as pd,torch,timesfm
from torch import nn
from timesfm.torch import util
torch.set_num_threads(4)

class Adapter(nn.Module):
    def __init__(self,linear):
        super().__init__()
        self.base=linear
        self.a=nn.Linear(linear.in_features,4,bias=False)
        self.b=nn.Linear(4,linear.out_features,bias=False)
        nn.init.zeros_(self.b.weight)
    def forward(self,x):
        return self.base(x)+2*self.b(self.a(x))

def median(model,x,h):
    # Differentiable prefill with TimesFM cumulative patch normalisation.
    x=torch.cat([x,-x])
    pad=(-x.shape[1])%model.p
    mask=nn.functional.pad(torch.zeros_like(x,dtype=torch.bool),(pad,0),value=True)
    raw=nn.functional.pad(x,(pad,0))
    mean=raw.mean(1,keepdim=True)
    std=raw.std(1,keepdim=True)
    z=util.revin(raw,mean,std,reverse=False).reshape(len(x),-1,model.p)
    mask=mask.view_as(z)
    n=mu=sd=torch.zeros(len(x))
    stats=[]
    for j in range(z.size(1)):
        (n,mu,sd),_=util.update_running_stats(n,mu,sd,z[:,j],mask[:,j])
        stats.append((mu,sd))
    m,s=[torch.stack(t,1) for t in zip(*stats)]
    a=util.revin(z,m,s,reverse=False).masked_fill(mask,0.)
    (_,_,pf,_),_=model(a,mask)
    f=util.revin(pf,m,s,reverse=True).reshape(len(x),-1,model.o,model.q)[:,-1,:h,5]
    pos,neg=(f*std+mean).chunk(2)
    return (pos-neg)/2

def run(tag,cut,w,context,h):
    torch.manual_seed(35)
    d=pd.read_csv(tag+'.csv')
    assert d.date.is_unique and d.date.is_monotonic_increasing and len(d)==cut+(255 if h==1 else 60)
    y=d.close.to_numpy(float)
    assert np.isfinite(y).all() and (y>0).all()
    model=timesfm.TimesFM_2p5_200M_torch(torch_compile=False)
    model.load_checkpoint(str(Path(sys.argv[1]).resolve()))
    model.compile(timesfm.ForecastConfig(max_context=math.ceil(context/32)*32,max_horizon=128,per_core_batch_size=16,normalize_inputs=True))
    net=model.model.cpu().eval().requires_grad_(False)
    tr=torch.tensor(y[:cut],dtype=torch.float32).unfold(0,w+h,1)
    def predict(x):
        with torch.no_grad():
            return np.concatenate([model.forecast(horizon=128,inputs=[u.copy() for u in group])[0][:len(group),:h] for group in np.array_split(x,math.ceil(len(x)/16))])
    test=np.stack([y[i-context:i] for i in range(cut,len(y))]).astype('float32')
    ref=predict(test)
    print(tag,'original',ref[:2],len(tr))
    control=tr[:8,:w]
    # Compare train forward to public forecast with the same padding.
    with torch.no_grad():
        check=torch.tensor(test[:8])
        np.testing.assert_allclose(median(net,check,h).numpy(),ref[:8],atol=.1,rtol=0)
        before=median(net,control,h)
    modules=list(net.stacked_xf)[-4:]
    for layer in modules:layer.attn.out=Adapter(layer.attn.out)
    params=[p for p in net.parameters() if p.requires_grad]
    assert len(params)==8
    print(tag,'parameters',sum(p.numel() for p in params))
    assert torch.equal(before,median(net,control,h))
    opt=torch.optim.AdamW(params,lr=0.0002,weight_decay=.01)
    for step in range(12):
        batch=tr[torch.randint(len(tr),(8,))]
        x=batch[:,:w]
        f=median(net,x,h)
        loss=((f-batch[:,w:]).abs()/x.std(1,keepdim=True)).mean()
        assert loss.isfinite()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params,1.)
        opt.step()
        print(tag,step+1,float(loss.detach()))
    tuned=predict(test)
    assert not np.array_equal(ref,tuned)
    torch.save({k:v.detach() for k,v in net.named_parameters() if v.requires_grad},tag+'_adapter.pt')
    for layer in modules:layer.attn.out=layer.attn.out.base
    np.testing.assert_allclose(predict(test),ref,atol=.01,rtol=0)
    for j in range(h):
        ix=np.arange(cut,len(y)-j)
        df=pd.DataFrame(dict(origin=d.date.values[ix-1],target=d.date.values[ix+j],last=y[ix-1],actual=y[ix+j],original=ref[:len(ix),j].astype(float),lora=tuned[:len(ix),j].astype(float)))
        df.to_csv(tag+str(j+1)+'_private.csv',index=False)
        diff=(df.original-df.actual).abs()-(df.lora-df.actual).abs()
        b=5 if tag=='daily' else 6
        rng=np.random.default_rng(42)
        idx=((rng.integers(len(ix),size=(10000,math.ceil(len(ix)/b),1))+np.arange(b))%len(ix)).reshape(10000,-1)[:,:len(ix)]
        lo,hi=np.percentile(diff.values[idx].mean(axis=1),[2.5,97.5])
        for method in ['last','original','lora']:
            real=np.sign(df.actual-df['last'])
            forecast=np.sign(df[method]-df['last'])
            hits=real==forecast
            assert not (real==0).any()
            metrics.append([tag,j+1,method,len(ix),df.target.iloc[0],df.target.iloc[-1],(df[method]-df.actual).abs().mean(),*((int(hits.sum()),100*hits.mean(),int((hits & (real>0)).sum()),int((hits & (real<0)).sum())) if method!='last' else (None,)*4),int((real>0).sum()),int((real<0).sum()),*((diff.mean(),lo,hi) if method=='lora' else (None,)*3)])
        print(metrics[-3:])
    pd.DataFrame(metrics,columns='frequency horizon method n first_target last_target mae hits accuracy_pct rises_correct falls_correct rises falls gain_vs_original lower95 upper95'.split()).to_csv('timesfm_lora.csv',index=False,float_format='%.6f')

if __name__=='__main__':
    metrics=[]
    run('daily',509,250,250,1)
    run('monthly',120,96,120,2)
