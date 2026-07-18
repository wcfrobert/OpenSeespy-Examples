import openseespy.opensees as ops

############################################
# SETUP
############################################
# wipe all previous data
ops.wipe()

# start 2D model with 3 DOF (FX, FY, RZ)
ops.model("Basic", "-ndm", 2, "-ndf", 3)


############################################
# NODES
############################################
# add nodes: node_tag, X, Y
ops.node(1, 0, 0)
ops.node(2, 144, 0)
ops.node(3, 216, 0)
ops.node(4, 288, 0)
ops.node(5, 432, 0)


############################################
# ELEMENTS
############################################
# geometric transformation (local axis definition): type, tag
ops.geomTransf("Linear", 1)

# define beam elements: "elasticBeamColumn", element_tag, nodei_tag, nodej_tag, A, E, I, geomtransf_tag
A = 999   # area doesn't matter no axial force in beam
E = 29000 # ksi
I1 = 450  # in^4
I2 = 900  # in^4
ops.element("elasticBeamColumn", 1,   1, 2,   A, E, I1, 1)
ops.element("elasticBeamColumn", 2,   2, 3,   A, E, I2, 1)
ops.element("elasticBeamColumn", 3,   3, 4,   A, E, I2, 1)
ops.element("elasticBeamColumn", 4,   4, 5,   A, E, I1, 1)


############################################
# SUPPORT FIXITY
############################################
# set support fixity: node_tag, UX, UY, RZ
ops.fix(1, 1, 1, 0)
ops.fix(5, 0, 1, 0)



############################################
# LOADING
############################################
# linearly ramp up loading from 0 to full amplitude
ops.timeSeries("Linear", 1)

# put all load into a single load pattern
ops.pattern("Plain", 1, 1)

# apply nodal loads: node_tag, Fx, Fy, Mz
ops.load(2, 0, -6, 0)
ops.load(3, 0, -8, 0)
ops.load(4, 0, -6, 0)


############################################
# ANALYSIS
############################################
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



############################################
# RESULTS
############################################
# displacement at node 3, DOF 2
d3 = ops.nodeDisp(3, 2)

# member end forces
FEF1 = ops.eleResponse(1, "localForce")

# support reactions
ops.reactions() 
R1 = ops.nodeReaction(1, 2)
R5 = ops.nodeReaction(5, 2)

# print results
print("\nDisplacements:")
print("\t node 3:  Expected: -1.55 in   Calculated: {:.2f} in".format(d3))

print("\nReactions:")
print("\t node 1:  Expected: 10.0 k   Calculated: {:.1f} k".format(R1))
print("\t node 5:  Expected: 10.0 k   Calculated: {:.1f} k".format(R5))
