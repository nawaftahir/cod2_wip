import sys
p=sys.argv[1]+'/src/EffectsCore/FxPrimitives.cpp'; s=open(p,encoding='latin1',newline='').read()
o=''.join('class %s;\n'%x for x in 'OrientedParticle Line Effect Emitter Tail Particle Cloud Light Cylinder'.split())
n=''.join('class %s;\n'%x for x in 'Light Cylinder OrientedParticle Line Effect Emitter Tail Particle Cloud'.split())
if '\r\n' in s: o,n=o.replace('\n','\r\n'),n.replace('\n','\r\n')
assert s.count(o)==1; open(p,'w',encoding='latin1',newline='').write(s.replace(o,n))
