from pathlib import Path
src=Path('../plasticity-20261217/bench.cpp').read_text()
Path('previous.hpp').write_text(src[:src.index('int main(')])
body=src[src.index('template<Mode M>'):src.index('int main(')]
body=body.replace('Stats trial(const Stream& s)', 'Stats traced(const Stream& s,Trace& log)')
body=body.replace('        bool shift=false;', '        log[t].idx=b;\n        bool shift=false;')
body=body.replace('    }\n    return r;', '        copy_n(net,6,log[t].net);\n    }\n    return r;')
assert 'copy_n' in body and 'log[t].idx' in body
Path('reference.hpp').write_text(body+"""
template<Mode M> void check_ref(const Stream& s,const Data& d,Trace& log){
    Stats u=traced<M>(s,log);
    Stats v=kernel<M==guard,true>(d,&log);
    assert(u.hits==v.hits && u.updates==v.updates && u.resets==v.resets && u.decays==v.decays);
}
""")
