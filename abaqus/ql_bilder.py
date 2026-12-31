# -*- coding: utf-8 -*-
# Bilder aus den Querlenker-ODBs (File -> Run Script). Verformung 5-fach ueberhoeht.
from abaqus import *
from abaqusConstants import *
import os, math, traceback
try:  # Abaqus ueberschreibt max/min
    from builtins import max, min
except ImportError:
    from __builtin__ import max, min

WORK = os.path.join(os.environ.get('QUERLENKER_DIR', r'C:\Querlenker'), '05_Abaqus')
OUT = os.path.join(WORK, 'bilder')
if not os.path.isdir(OUT):
    os.makedirs(OUT)

def log(s):
    print(s)
    f = open(os.path.join(OUT, 'bilder_log.txt'), 'a'); f.write(s + '\n'); f.close()

vp = session.viewports['Viewport: 1']
session.printOptions.setValues(vpDecorations=OFF, vpBackground=ON, reduceColors=False)
session.pngOptions.setValues(imageSize=(1600, 900))

def laden(name):
    odb = session.openOdb(name=os.path.join(WORK, name + '.odb'), readOnly=True)
    vp.setValues(displayedObject=odb)
    d = vp.odbDisplay
    d.display.setValues(plotState=(CONTOURS_ON_DEF, UNDEFORMED))
    d.commonOptions.setValues(deformationScaling=UNIFORM, uniformScaleFactor=5.0)
    try:
        d.basicOptions.setValues(renderBeamProfiles=ON)   # I-Profil sichtbar
    except Exception:
        log('Profildarstellung nicht moeglich: ' + traceback.format_exc().splitlines()[-1])
    vp.viewportAnnotationOptions.setValues(triad=ON, title=OFF, state=ON, compass=OFF, legend=ON)
    return odb

def ansicht(view):
    vp.view.setValues(session.views[view])
    vp.view.fitView()
    vp.view.zoom(zoomFactor=0.85)

def bild(name):
    session.printToFile(fileName=os.path.join(OUT, name), format=PNG, canvasObjects=(vp,))

def umax(frame):
    m = 0.0
    for v in frame.fieldOutputs['U'].values:
        m = max(m, math.sqrt(v.data[0]**2 + v.data[1]**2 + v.data[2]**2))
    return m

# 1) Linear: Verschiebung je Lastfall
try:
    odb = laden('ql_elast')
    steps = list(odb.steps.keys())
    for i in range(len(steps)):
        vp.odbDisplay.setFrame(step=i, frame=len(odb.steps[steps[i]].frames) - 1)
        vp.odbDisplay.setPrimaryVariable(variableLabel='U', outputPosition=NODAL,
                                         refinement=(INVARIANT, 'Magnitude'))
        for view in ('Top', 'Iso'):
            ansicht(view); bild('linear_%s_%s' % (steps[i], view))
    log('linear ok')
except Exception:
    log(traceback.format_exc())

# 2) Riks: bis u = 15 mm, ca. 30 Bilder je Lastfall, plastische Dehnung PEEQ
for lf in (1, 3, 6):
    try:
        odb = laden('ql_riks_LF%d' % lf)
        frames = odb.steps['LF%d' % lf].frames
        last = 0
        for k in range(len(frames)):
            if umax(frames[k]) > 15.3:
                break
            last = k
        vp.odbDisplay.setFrame(step=0, frame=last)
        vp.odbDisplay.setPrimaryVariable(variableLabel='PEEQ', outputPosition=INTEGRATION_POINT)
        peak = 0.0
        for v in frames[last].fieldOutputs['PEEQ'].values:
            peak = max(peak, v.data)
        vp.odbDisplay.contourOptions.setValues(maxAutoCompute=OFF, maxValue=max(peak, 0.001),
                                               minAutoCompute=OFF, minValue=0.0)
        # gleichmaessig in der Verschiebung abtasten
        u = [umax(frames[k]) for k in range(last + 1)]
        pick = []
        for n in range(31):
            ziel = u[-1] * n / 30.0
            k = 0
            while k < last and u[k] < ziel:
                k += 1
            pick.append(k)
        for view in ('Top', 'Iso'):
            ansicht(view)
            for n in range(len(pick)):
                vp.odbDisplay.setFrame(step=0, frame=pick[n])
                bild('riks_LF%d_%s_%02d' % (lf, view, n))
        log('LF%d ok: %d Bilder, u_max %.2f mm' % (lf, len(pick), u[-1]))
    except Exception:
        log(traceback.format_exc())
log('FERTIG')
