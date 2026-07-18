import openseespy.opensees as ops

################################################
# FIRST MODEL - DRAW COLUMN BOTTOM TO TOP
################################################
# wipe all previous data
ops.wipe()

# start 2D model with 3 DOF (FX, FY, RZ)
ops.model("Basic", "-ndm", 2, "-ndf", 3)

# add nodes: node_tag, X, Y
ops.node(1, 0, 0)
ops.node(2, 0, 120)
ops.node(3, 96, 120)

# geometric transformation (local axis definition): type, tag
ops.geomTransf("Linear", 1) # local axis depends on draw order for 2D

# define beam elements: "elasticBeamColumn", element_tag, nodei_tag, nodej_tag, A, E, I, geomtransf_tag
A = 999   # area doesn't matter no axial force in beam
E = 29000 # ksi
I = 600   # in^4
ops.element("elasticBeamColumn", 1,   1, 2,   A, E, I, 1) # DRAW FROM 1 to 2
ops.element("elasticBeamColumn", 2,   2, 3,   A, E, I, 1)

# set support fixity: node_tag, UX, UY, RZ
ops.fix(1, 1, 1, 0)
ops.fix(3, 0, 1, 0)

# linearly ramp up loading from 0 to full amplitude
ops.timeSeries("Linear", 1)

# put all load into a single load pattern
ops.pattern("Plain", 1, 1)

# apply element loads: "-ele", element_tag, "-type", "-beamUniform", Wy, Wx
ops.eleLoad('-ele', 1, '-type', '-beamUniform', -4/12, 0) # +X direction load

# boiler plate options for linear elastic analysis
ops.algorithm("Linear")
ops.constraints("Transformation")
ops.numberer("RCM")
ops.system("UmfPack")

# apply load in a single step
ops.integrator("LoadControl", 1)

# perform the analysis in a single step
ops.analysis("Static")
ops.analyze(1)

# displacement at node 3, DOF 1 (X)
d3 = ops.nodeDisp(3, 1)

# support reactions
ops.reactions() 
R1 = ops.nodeReaction(1)
R3 = ops.nodeReaction(3)

# member end forces
FEF1 = ops.eleResponse(1, "localForce")

# print results
print("\nDisplacements:")
print("\t node 3:  Expected: 1.36 in   Calculated: {:.2f} in".format(d3))

print("\nReactions:   FX,       FY,    MZ")
print("\t node 1:  {:.1f}   {:.1f}  {:.1f}".format(*R1))
print("\t node 3:  {:.1f}      {:.1f}   {:.1f}".format(*R3))

print("\nColumn drawn bottom to top")
print("--------------------------------------")
print(" Fxi,   Fyi,     Mzi,     Fxj,  Fyj,   Mzj")
print("{:.1f}   {:.1f}    {:.1f}    {:.1f}   {:.1f}  {:.1f}".format(*FEF1))



################################################
# SECOND MODEL - DRAW COLUMN TOP TO BOTTOM
################################################
ops.wipe()
ops.model("Basic", "-ndm", 2, "-ndf", 3)
ops.node(1, 0, 0)
ops.node(2, 0, 120)
ops.node(3, 96, 120)
ops.geomTransf("Linear", 1) 
ops.element("elasticBeamColumn", 1,   2, 1,   A, E, I, 1) # DRAW FROM 2 to 1
ops.element("elasticBeamColumn", 2,   2, 3,   A, E, I, 1)
ops.fix(1, 1, 1, 0)
ops.fix(3, 0, 1, 0)
ops.timeSeries("Linear", 1)
ops.pattern("Plain", 1, 1)
ops.eleLoad('-ele', 1, '-type', '-beamUniform', 4/12, 0) # +X direction load
ops.algorithm("Linear")
ops.constraints("Transformation")
ops.numberer("RCM")
ops.system("UmfPack")
ops.integrator("LoadControl", 1)
ops.analysis("Static")
ops.analyze(1)
print("\nColumn drawn top to bottom")
print("--------------------------------------")
FEF1 = ops.eleResponse(1, "localForce")
print(" Fxi,   Fyi,     Mzi,     Fxj,   Fyj,   Mzj")
print("{:.1f}   {:.1f}    {:.1f}    {:.1f}   {:.1f}  {:.1f}".format(*FEF1))