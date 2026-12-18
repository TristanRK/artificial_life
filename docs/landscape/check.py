"""Independent linear analysis of the Phase 0B reference point. Requires NumPy."""
import numpy as np

rain, d, c, g, k, loss = 1.1, .25, 10., .05, 5., .2
w = d*k/(c*g-d)
p = c*(rain-loss*w)/d
a = .2*(p+1)/(p+5)
o = rain/a
u = g*p*w/(w+k)
assert np.allclose([rain-a*o,a*o-u-loss*w,c*u-d*p],0)
print("O W P", o,w,p)
for feedback in (True,False):
    b = .2*4*o/(p+5)**2 if feedback else 0.
    uw, up = g*p*k/(w+k)**2, g*w/(w+k)
    jac = np.array([[-a,0,-b],[a,-loss-uw,b-up],[0,c*uw,c*up-d]])
    for surface in (100,0):
        for h in (2,1):
            n = 400//h
            axis = 4*np.sin(np.pi*np.arange(n//2+1)/n)**2/h**2
            q = axis[:,None]+axis[None,:]
            matrices = jac-q[:,:,None,None]*np.diag([surface,.1,.1])
            rates = np.linalg.eigvals(matrices).real.max(axis=-1)
            peak = np.unravel_index(rates.argmax(),rates.shape)
            print(feedback,surface,h,'uniform',round(rates[0,0],6),
                  'peak',round(rates[peak],6),'mode',tuple(map(int,peak)))
