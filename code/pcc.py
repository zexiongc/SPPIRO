import sys
import math
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Geometry parameters for PCC (all in mm)
r = 34.6       # 34.6 mm
c_n = 6.0
bottom_length = 35.0
top_length    = 22.0
a1 = math.pi/2.0
a2 = a1 + 2.0*math.pi/3.0
a3 = a1 + 4.0*math.pi/3.0
MIN = 1e-4

def get_length(xs):
    """
    Given an angle (or list of angles), returns actuator lengths in mm.
    """
    def _eval(x):
        return (1.327e-10*x**5
                - 7.894e-08*x**4
                + 1.314e-05*x**3
                - 0.001259*x**2
                - 0.1502*x
                + 80.92)

    if isinstance(xs, (list, tuple)):
        return [_eval(x) for x in xs]
    return _eval(xs)

# -- [pcc_solve, rotation matrices, plotting helpers, update_base] --
# (unchanged from your last version)
def pcc_solve(lengths, base_pos, base_normal):
    L1, L2, L3 = lengths

    if abs(L1-L2) < MIN and abs(L1-L3) < MIN:
        x=y=0.0
        z=L1
        phi=0.0
        rho=float('inf')
        theta=0.0
    else:
        # φ
        if abs(L1-L3) < MIN:
            phi = math.pi if (L2 < L1) else 0.0
        else:
            K = (L1-L2)/(L1-L3)
            if abs(K-1.0)<MIN:
                phi = math.pi/2.0 if K>1.0 else -math.pi/2.0
            else:
                phi = math.atan((K+1.0)/(math.sqrt(3)*(K-1.0)))

        # ρ
        try:
            rho = r*(L1*math.cos(a2-phi) - L2*math.cos(a1-phi)) / (L1-L2)
            if math.isnan(rho): raise Exception
        except:
            rho = r*(L1*math.cos(a3-phi) - L3*math.cos(a1-phi)) / (L1-L3)

        # θ
        denom = 2.0*c_n*(rho - r*math.cos(a1-phi))
        val = L1/denom
        val = max(min(val,1.0),-1.0)
        theta = 2.0*c_n*math.asin(val)

        # local coords
        cosφ, sinφ = math.cos(phi), math.sin(phi)
        cosθ, sinθ = math.cos(theta), math.sin(theta)
        x = rho*cosφ*(1 - cosθ) + top_length*sinθ*cosφ
        y = rho*sinφ*(1 - cosθ) + top_length*sinθ*sinφ
        z = rho*sinθ + bottom_length + top_length*cosθ

    # local→global
    local_eff = np.array([x, y, z])
    Rb = rotation_from_a_to_b(np.array([0,0,1]), base_normal)
    global_eff = base_pos + Rb @ local_eff

    # normal
    Rloc = get_rotation_matrix(phi, theta)
    ee_norm_glob = Rb @ (Rloc @ np.array([0,0,1]))

    k_eff = 0.0 if math.isinf(rho) else (1.0/rho)
    return (*global_eff, phi, k_eff, theta, ee_norm_glob)

def get_rotation_matrix(phi, theta):
    cφ, sφ = math.cos(phi), math.sin(phi)
    cθ, sθ = math.cos(theta), math.sin(theta)
    return np.array([
        [cφ*cφ*(cθ-1)+1,   sφ*cφ*(cθ-1),  -cφ*sθ],
        [sφ*cφ*(cθ-1),     sφ*sφ*(cθ-1)+1,-sφ*sθ],
        [cφ*sθ,            sφ*sθ,          cθ]
    ])

def rotation_from_a_to_b(a, b):
    a, b = a/np.linalg.norm(a), b/np.linalg.norm(b)
    v = np.cross(a,b); c = np.dot(a,b)
    if np.linalg.norm(v)<1e-9: return np.eye(3)
    s = np.linalg.norm(v)
    vx = np.array([[0,-v[2],v[1]], [v[2],0,-v[0]], [-v[1],v[0],0]])
    return np.eye(3) + vx + vx@vx*((1-c)/(s*s))

def plot_normal_vector(ax, center, normal, length=10, color='green'):
    if np.linalg.norm(normal)<1e-9: return
    n = normal/np.linalg.norm(normal)
    ax.quiver(*center, *(n*length), color=color, arrow_length_ratio=0.3)

def plot_straight_line(ax, p1, p2, color='yellow'):
    ax.plot([p1[0],p2[0]], [p1[1],p2[1]], [p1[2],p2[2]],
            color=color, linewidth=2)

def plot_constant_curvature_arc(ax, φ, κ, θ, arc_len,
                                num_points=50, color='yellow',
                                base_pos=np.zeros(3), base_normal=np.array([0,0,1]),
                                circle_radius=2):
    Rb = rotation_from_a_to_b(np.array([0,0,1]), base_normal)
    s_vals = np.linspace(0, abs(θ), num_points)
    x_loc = (1 - np.cos(s_vals))*(1/κ)
    z_loc = np.sin(s_vals)*(1/κ)
    x_rot = x_loc*np.cos(φ);  y_rot = x_loc*np.sin(φ)
    pts = np.vstack((x_rot, y_rot, z_loc)).T
    pts_glob = np.array([base_pos + Rb@p for p in pts])
    ax.plot(pts_glob[:,0], pts_glob[:,1], pts_glob[:,2],
            color=color, linewidth=2)

def set_axes_equal(ax):
    ax.set_xlim3d(-150,150)
    ax.set_ylim3d(-150,150)
    ax.set_zlim3d(-150,150)

def update_base(ee_norm, ee_pos, lengths, base_normal, base_pos):
    L1, L2, L3 = lengths
    straight = abs(L1-L2)<MIN and abs(L1-L3)<MIN

    if straight:
        new_norm = ee_norm/np.linalg.norm(ee_norm)
        return ee_pos - L1*new_norm, new_norm

    xg, yg, zg, φ, κ, θ, new_norm = pcc_solve(lengths, base_pos, base_normal)
    disp = np.array([xg, yg, zg]) - base_pos
    return ee_pos - disp, new_norm


def main():
    plt.ion()
    fig = plt.figure()
    ax  = fig.add_subplot(111, projection='3d')
    ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    set_axes_equal(ax)

    base_pos    = np.zeros(3)
    base_normal = np.array([0,0,1])
    base_dot   = ax.scatter(*base_pos, c='red',   s=80, label='Base')
    base_arr   = plot_normal_vector(ax, base_pos, base_normal, length=15, color='magenta')
    ax.legend(); plt.draw()

    phase = 0
    ee_pos = ee_norm = None
    ee_dot = ee_arr = None

    while plt.fignum_exists(fig.number):
        user = input("Enter θ1 θ2 θ3 (angles) and circle_radius, or 'exit': ").strip()
        if user.lower() in ('exit','quit'):
            break

        parts = user.split()
        if len(parts) != 4:
            print("▶ need exactly 4 values.")
            continue

        try:
            θ1, θ2, θ3, circle_radius = map(float, parts)
        except ValueError:
            print("▶ invalid numbers.")
            continue

        # convert angles → lengths
        lengths = get_length([θ1, θ2, θ3])  # returns [L1,L2,L3] in mm
        straight = abs(lengths[0]-lengths[1])<MIN and abs(lengths[0]-lengths[2])<MIN

        if phase == 0:
            xg, yg, zg, φ, κ, θ, ee_norm = pcc_solve(lengths, base_pos, base_normal)
            ee_pos = np.array([xg, yg, zg])
            print(f"EE → pos {ee_pos}, normal {ee_norm}")

            if ee_dot: ee_dot.remove()
            if ee_arr: ee_arr.remove()
            ee_dot = ax.scatter(*ee_pos, c='blue', s=60, label='EE')
            ee_arr = plot_normal_vector(ax, ee_pos, ee_norm, length=15)

            if straight:
                plot_straight_line(ax, base_pos, ee_pos)
            else:
                arc_len = np.linalg.norm(ee_pos - base_pos)
                plot_constant_curvature_arc(ax, φ, κ, θ,
                                            arc_len,
                                            base_pos=base_pos,
                                            base_normal=base_normal,
                                            circle_radius=circle_radius)
            phase = 1

        else:
            base_pos, base_normal = update_base(ee_norm, ee_pos, lengths,
                                                base_normal, base_pos)
            print(f"Base → pos {base_pos}, normal {base_normal}")

            base_dot.remove()
            if base_arr:
                base_arr.remove()
            base_dot = ax.scatter(*base_pos, c='red', s=80, label='Base')
            base_arr = plot_normal_vector(ax, base_pos, base_normal,
                                          length=15, color='magenta')
            phase = 0

        plt.draw()

    plt.ioff()
    plt.show()


if __name__ == "__main__":
    main()
