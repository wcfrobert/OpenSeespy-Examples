import openseespy.opensees as ops
import numpy as np
import matplotlib.pyplot as plt


def build_beam_model(n_segment):
    """
    function to build a fixed-fixed beam model with uniform load.
    Beam spans = 360 in, I = 800 in^4, E = 29000 ksi, w = 0.25 k/in
    """
    # constants
    L = 360    # in
    E = 29000  # ksi
    A = 80     # in^2
    I = 800    # in^4
    wy = -0.25  # k/in
    
    # list of nodal coordinates
    xcoord = np.linspace(0, L, n_segment+1)
    
    # start 2D model with 3 DOF (FX, FY, RZ)
    ops.model("Basic", "-ndm", 2, "-ndf", 3)

    # add nodes: node_tag, X, Y
    for i in range(len(xcoord)):
        tag = int(i) + 1
        x = xcoord[i]
        ops.node(tag, x, 0)

    # geometric transformation (local axis definition): type, tag
    ops.geomTransf("Linear", 1)

    # define beam elements: "elasticBeamColumn", element_tag, nodei_tag, nodej_tag, A, E, I, geomtransf_tag
    for i in range(len(xcoord) - 1):
        ele_tag = int(i) + 1
        node1_tag = ele_tag
        node2_tag = ele_tag + 1
        ops.element("elasticBeamColumn", ele_tag,   node1_tag, node2_tag,   A, E, I, 1)

    # set support fixity: node_tag, UX, UY, RZ
    ops.fix(1, 1, 1, 1)
    ops.fix(n_segment+1, 1, 1, 1)

    # linearly ramp up loading from 0 to full amplitude
    ops.timeSeries("Linear", 1)

    # put all load into a single load pattern
    ops.pattern("Plain", 1, 1)

    # apply element loads: "-ele", element_tag, "-type", "-beamUniform", Wy, Wx
    for i in range(len(xcoord) - 1):
        ele_tag = int(i) + 1
        ops.eleLoad('-ele', ele_tag, '-type', '-beamUniform', wy, 0)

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
    ops.reactions() 

def interpolate_shear(x, L, V1, V2):
    """interpolate moment linearly between nodes"""
    N1 = 1 - x/L
    N2 = x/L
    return N1*V1 + N2*V2

def interpolate_moment(x, L, M1, M2):
    """interpolate moment linearly between nodes"""
    N1 = 1 - x/L
    N2 = x/L
    return N1*M1 + N2*M2

def interpolate_disp(x, L, v1, theta1, v2, theta2):
    """interpolate transverse displacement between nodes using a cubic spline"""
    # hermite shape functions
    N1 = 1 - 3*(x/L)**2 + 2*(x/L)**3
    N2 = x*(1 - x/L)**2
    N3 = 3*(x/L)**2 - 2*(x/L)**3
    N4 = x*((x/L)**2 - x/L)
    return N1*v1 + N2*theta1 + N3*v2 + N4*theta2



##############################
# Theoretical solution
##############################
w = -0.25   # k/in
L = 360    # in
E = 29000  # ksi
I = 800    # in^4

# Fixed-fixed beam under uniform load
x = np.linspace(0, L, 37)
V = -w*(L/2 - x)
M = -(w / 12) * (6 * L * x - L**2 - 6 * x**2)
d = (w * x**2) / (24 * E * I) * (L - x)**2
 

##############################
# Numerical models
##############################
segments = 6
# building opensees beam model
ops.wipe()
build_beam_model(segments)

# gather numerical results and interpolate between nodes
x_ops = []
V_ops = []
M_ops = []
d_ops = []
for i in range(segments):
    start_tag = i + 1 
    end_tag = i + 2
    ele_tag = i + 1
    L_start = 360/segments*i
    L_end = 360/segments*(i+1)
    L_segment = L_end - L_start
    
    end_disp_i = ops.nodeDisp(i+1)
    end_disp_j = ops.nodeDisp(i+2)
    end_forces = ops.eleResponse(i+1, "localForce")
    
    v1 = end_disp_i[1]
    v2 = end_disp_j[1]
    theta1 = end_disp_i[2]
    theta2 = end_disp_j[2]
    
    # sign adjustment to plot correctly
    M1 = end_forces[2]
    M2 = end_forces[5]
    V1 = end_forces[1]
    V2 = end_forces[4]
    print(end_forces)
    
    same_sign = M1*M2 >=0 
    # if same_sign: # double curvature
    #     if M1 > 0:# negative to positive
    #         M1 = -M1
    #         M2 = M2
    #     else: # positive to negative
    #         M1 = -M1
    #         M2 = M2
            
    # else: # single curvature
    #     if M1 > 0: # negative bending
    #         M1 = -M1
    #         M2 = M2
    #     else: # positive bending
    #         M1 = -M1
    #         M2 = M2
    M1 = -M1
    V1 = +V1
    V2 = -V2

    x_sta = np.linspace(L_start, L_end, 20)
    V_sta = interpolate_moment(x_sta - L_start, L_segment, V1, V2)
    M_sta = interpolate_moment(x_sta - L_start, L_segment, M1, M2)
    d_sta = interpolate_disp(x_sta - L_start, L_segment, v1, theta1, v2, theta2)
    
    x_ops = np.append(x_ops, x_sta)
    V_ops = np.append(V_ops, V_sta)
    M_ops = np.append(M_ops, M_sta)
    d_ops = np.append(d_ops, d_sta)
    



##############################
# Plot results
##############################
# Pad zeros at the supports
x = np.concatenate(([x[0]], x, [x[-1]]))
V = np.concatenate(([0], V, [0]))
M = np.concatenate(([0], M, [0]))
d = np.concatenate(([0], d, [0]))

x_ops = np.concatenate(([x_ops[0]], x_ops, [x_ops[-1]]))
V_ops = np.concatenate(([0], V_ops, [0]))
M_ops = np.concatenate(([0], M_ops, [0]))
d_ops = np.concatenate(([0], d_ops, [0]))


# Figure 0: Shear
fig0, ax0 = plt.subplots(figsize=(11, 8.5))
ax0.plot(x, V, color="grey", lw=1.5, linestyle='--', label="Theoretical")
ax0.plot(x_ops, V_ops, color="darkred", lw=2, label= f"Numerical - {segments} Segments")
ax0.axhline(0, color="k", lw=0.8)
ax0.set_title("Shear Diagram Comparison", pad=30)
ax0.set_xlabel("x (inches)")
ax0.set_ylabel("Shear (kips)")
ax0.grid(True, alpha=0.3)
ax0.legend(loc="upper center")
fig0.tight_layout()

# Figure 1: Moment
fig1, ax1 = plt.subplots(figsize=(11, 8.5))
ax1.plot(x, M, color="grey", lw=1.5, linestyle='--', label="Theoretical")
ax1.plot(x_ops, M_ops, color="darkred", lw=2, label= f"Numerical - {segments} Segments")
ax1.axhline(0, color="k", lw=0.8)
ax1.set_title("Moment Diagram Comparison", pad=30)
ax1.set_xlabel("x (inches)")
ax1.set_ylabel("Moment (k.in)")
ax1.grid(True, alpha=0.3)
ax1.legend(loc="center")
ax1.invert_yaxis()
fig1.tight_layout()
 
# Figure 2: Displacement
fig2, ax2 = plt.subplots(figsize=(11, 8.5))
ax2.plot(x, d, color="grey", lw=1.5, linestyle='--', label="Theoretical")
ax2.plot(x_ops, d_ops, color="darkred", lw=2, label= f"Numerical - {segments} Segments")
ax2.axhline(0, color="k", lw=0.8)
ax2.set_title("Deflection Comparison", pad=30)
ax2.set_xlabel("x (inches)")
ax2.set_ylabel("Deflection (in)")
ax2.grid(True, alpha=0.3)
ax2.legend(loc="center")
fig2.tight_layout()

