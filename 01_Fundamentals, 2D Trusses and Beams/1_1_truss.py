import openseespy.opensees as ops

############################################
# SETUP
############################################
# wipe all previous data
ops.wipe()

# start 2D model with only 2 degrees of freedom (X, Y)
# unique to trusses, we are not considering RZ
ops.model("Basic", "-ndm", 2, "-ndf", 2)


############################################
# NODES
############################################
# add nodes: node_tag, X, Y
ops.node(1, 0,   0)
ops.node(2, 120, 0)
ops.node(3, 240, 0)
ops.node(4, 360, 0)
ops.node(5, 240, 120)
ops.node(6, 120, 120)


############################################
# ELEMENTS
############################################
# define steel material: material_tag, E = 29000 ksi
ops.uniaxialMaterial("Elastic", 1, 29000)

# define truss elements: "Truss", element_tag, nodei_tag, nodej_tag, A, material_tag
ops.element("Truss", 1,   1, 2,   0.5, 1)
ops.element("Truss", 2,   2, 3,   0.5, 1)
ops.element("Truss", 3,   3, 4,   0.5, 1)
ops.element("Truss", 4,   4, 5,   0.5, 1)
ops.element("Truss", 5,   5, 6,   0.5, 1)
ops.element("Truss", 6,   6, 1,   0.5, 1)
ops.element("Truss", 7,   2, 6,   0.5, 1)
ops.element("Truss", 8,   2, 5,   0.5, 1)
ops.element("Truss", 9,   3, 5,   0.5, 1)


############################################
# SUPPORT FIXITY
############################################
# set support fixity: node_tag,  X   Y
ops.fix(1, 1, 1)
ops.fix(4, 0, 1)


############################################
# LOADS
############################################
# define loading which will follow a three-step process
# 1 - linearly ramp up loading from 0 to full amplitude
ops.timeSeries("Linear", 1)

# 2 - put all load into a single load pattern
ops.pattern("Plain", 1, 1)

# 3 - apply nodal loads: node_tag, Fx, Fy
ops.load(2, 0, -4)
ops.load(3, 0, -4)


############################################
# ANALYSIS
############################################
# boiler plate options for linear elastic analysis
ops.algorithm("Linear")
ops.constraints("Transformation")
ops.numberer("RCM")
ops.system("UmfPack")

# apply loads in a single step
ops.integrator("LoadControl", 1.0)

# perform the analysis in a single step
ops.analysis("Static")
ops.analyze(1)


############################################
# RESULTS
############################################
# vertical displacement at node 3, DOF 2
d3 = ops.nodeDisp(3, 2)

# member axial forces (-ve is compression)
N1 = ops.eleResponse(1, "localForce")[2]
N2 = ops.eleResponse(2, "localForce")[2]
N3 = ops.eleResponse(3, "localForce")[2]
N4 = ops.eleResponse(4, "localForce")[2]
N5 = ops.eleResponse(5, "localForce")[2]
N6 = ops.eleResponse(6, "localForce")[2]
N7 = ops.eleResponse(7, "localForce")[2]
N8 = ops.eleResponse(8, "localForce")[2]
N9 = ops.eleResponse(9, "localForce")[2]

# support reactions
ops.reactions() # compute reaction at restrained DOF
R1 = ops.nodeReaction(1, 2)
R4 = ops.nodeReaction(4, 2)

# print out results
print("\nDisplacements:")
print("\t node 3:  Expected: -0.204 in   Calculated: {:.3f} in".format(d3))

print("\nMember Axial Forces:")
print("\t element 1:  Expected 4.00 k    Calculated: {:.2f} k".format(N1))
print("\t element 2:  Expected 4.00 k    Calculated: {:.2f} k".format(N2))
print("\t element 3:  Expected 4.00 k    Calculated: {:.2f} k".format(N3))
print("\t element 4:  Expected -5.67 k   Calculated: {:.2f} k".format(N4))
print("\t element 5:  Expected -4.00 k   Calculated: {:.2f} k".format(N5))
print("\t element 6:  Expected -5.67 k   Calculated: {:.2f} k".format(N6))
print("\t element 7:  Expected 4.00 k    Calculated: {:.2f} k".format(N7))
print("\t element 8:  Expected 0.00 k    Calculated: {:.2f} k".format(N8))
print("\t element 9:  Expected 4.00 k    Calculated: {:.2f} k".format(N9))

print("\nReactions:")
print("\t node 1: Expected: 4.0 k   Calculated: {:.1f} k".format(R1))
print("\t node 4: Expected: 4.0 k   Calculated: {:.1f} k".format(R4))
