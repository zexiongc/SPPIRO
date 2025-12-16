import numpy as np
from scipy.optimize import fsolve
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Geometry parameters (from the MATLAB code)
d = 22    # Distance from the chamber center to the base platform center
aa = 0    # Offset from base to the chamber cross-section (set to zero as in MATLAB)

def end_effector_equations(vars, q_meas):
    """
    Solve for phi, k, and theta such that:
      q1 = theta*(1/k - d*sin(phi))
      q2 = theta*(1/k + d*sin(pi/3 + phi))
      q3 = theta*(1/k - d*cos(pi/6 + phi))
    """
    phi, k, theta = vars
    q1, q2, q3 = q_meas

    eq1 = theta*(1.0/k - d*np.sin(phi)) - q1
    eq2 = theta*(1.0/k + d*np.sin(np.pi/3 + phi)) - q2
    eq3 = theta*(1.0/k - d*np.cos(np.pi/6 + phi)) - q3

    return [eq1, eq2, eq3]

def get_rotation_matrix(phi, theta):
    """
    Returns a 3x3 rotation matrix corresponding to bending angle theta
    in the plane of phi. This matrix follows the constant‐curvature approach.
    """
    c_phi = np.cos(phi)
    s_phi = np.sin(phi)
    c_theta = np.cos(theta)
    s_theta = np.sin(theta)
    R = np.array([
        [c_phi**2*(c_theta - 1) + 1,   s_phi*c_phi*(c_theta - 1),   -c_phi*s_theta],
        [s_phi*c_phi*(c_theta - 1),   s_phi**2*(c_theta - 1) + 1,  -s_phi*s_theta],
        [c_phi*s_theta,               s_phi*s_theta,               c_theta]
    ])
    return R

def solve_end_effector(q_meas, init_guess=(0.0, 0.05, 0.3)):
    """
    Given actuator lengths q_meas = [q1, q2, q3], solve for phi, k, theta.
    Then compute the end–effector position (x, y, z) and its normal vector.
    Enforces: k > 0, theta < 0, and z > 0.
    """
    # Special case: all three lengths are nearly equal
    if abs(q_meas[0]-q_meas[1]) < 1e-6 and abs(q_meas[1]-q_meas[2]) < 1e-6:
        base_normal = np.array([0, 0, 1])
        pos = q_meas[0] * base_normal  # along z
        ee_normal = base_normal.copy()
        return (pos[0], pos[1], pos[2], 0.0, 0.0, 0.0, ee_normal)

    sol, info, ier, mesg = fsolve(
        end_effector_equations, init_guess,
        args=(q_meas,),
        full_output=True,
        xtol=1e-12,
        maxfev=int(1e8)
    )
    if ier != 1:
        print("Solution not found:", mesg)
        return None

    phi, k, theta = sol

    # Enforce sign conventions:
    k_eff = abs(k)         # curvature > 0
    theta_eff = -theta     # ensure theta is negative

    # Constant curvature backbone:
    # In a plane, if the curvature is k (R = 1/k) and the bending angle is |theta_eff|,
    # a common parameterization is:
    #   x_local(s) = (1 - cos(s)) / k_eff,   z_local(s) = sin(s) / k_eff,  with s in [0, |theta_eff|]
    # Our computed tip is:
    #   x_tip = x_local(|theta_eff|)*cos(phi), y_tip = x_local(|theta_eff|)*sin(phi), z_tip = z_local(|theta_eff|)
    r0 = (1 - np.cos(abs(theta_eff))) / k_eff
    z0 = np.sin(abs(theta_eff)) / k_eff

    x = r0 * np.cos(phi)
    y = r0 * np.sin(phi)
    z = abs(z0)

    # Get the end-effector's normal vector using the rotation matrix.
    R = get_rotation_matrix(phi, theta_eff)
    base_normal = np.array([0.0, 0.0, 1.0])
    ee_normal = R @ base_normal

    return (x, y, z, phi, k_eff, theta_eff, ee_normal)

def plot_normal_vector(ax, center, normal, length=0.8, color='green'):
    """
    Plot a 3D arrow using quiver to indicate the normal direction.
    """
    if np.linalg.norm(normal) < 1e-9:
        return
    normal_unit = normal / np.linalg.norm(normal)
    ax.quiver(center[0], center[1], center[2],
              normal_unit[0], normal_unit[1], normal_unit[2],
              length=length, color=color, arrow_length_ratio=0.3)
    
def plot_straight_line(ax,pos1,pos2, color='yellow'):
    ax.plot([pos1[0],pos2[0]],[pos1[1],pos2[1]],[pos1[2],pos2[2]],color,linewidth = 2)

def plot_constant_curvature_arc(ax, phi, k_eff, theta_eff,ac_length,num_points=50,color='yellow'):
    """
    Plot the constant curvature arc (backbone) from the origin to the end-effector.
    If k_eff is very small (i.e. nearly a straight line), plot a straight line.
    The arc is computed in the bending plane, then rotated by phi.
    """
    # Use absolute bending angle for the arc (since theta_eff is negative)
    angle = abs(theta_eff)
    print(theta_eff)
    if theta_eff == 0:
        
        # k_eff is nearly zero => straight line from origin to tip
        tip = np.array([ (1 - np.cos(angle))/k_eff if k_eff>1e-12 else angle,
                         0,
                         np.sin(angle)/k_eff if k_eff>1e-12 else angle])
        
        tip_rot = np.array([tip[0]*np.cos(phi), tip[0]*np.sin(phi), tip[2]])
        print(tip_rot)
        ax.plot([0, 0], [0, 0], [0, ac_length], color=color, linewidth=2)
        return

    s_vals = np.linspace(0, angle, num_points)
    # In the bending plane (assume plane is x-z)
    x_local = (1 - np.cos(s_vals)) / k_eff
    z_local = np.sin(s_vals) / k_eff
    # y_local is zero.
    # Now rotate this plane by phi about the z-axis:
    x_rot = x_local * np.cos(phi)
    y_rot = x_local * np.sin(phi)
    z_rot = z_local  # unchanged

    ax.plot(x_rot, y_rot, z_rot, color=color, linewidth=2)

def set_axes_equal(ax):
    """
    Set equal scaling for all three axes.
    """
    x_limits = ax.get_xlim3d()
    y_limits = ax.get_ylim3d()
    z_limits = ax.get_zlim3d()

    x_range = x_limits[1] - x_limits[0]
    y_range = y_limits[1] - y_limits[0]
    z_range = z_limits[1] - z_limits[0]
    max_range = max(x_range, y_range, z_range)

    x_middle = np.mean(x_limits)
    y_middle = np.mean(y_limits)
    z_middle = np.mean(z_limits)

    half_range = 0.5 * max_range
    ax.set_xlim3d([x_middle - half_range, x_middle + half_range])
    ax.set_ylim3d([y_middle - half_range, y_middle + half_range])
    ax.set_zlim3d([z_middle - half_range, z_middle + half_range])


def update_base(eff_normal, eff_pos, q_meas_new, base_normal, base_pos):
    '''
    Parameters:
       eff_normal : (np.array) Current end-effector normal vector (global)
       eff_pos    : (np.array) Current end-effector position (global)
       q_meas_new : (list/array) New actuator lengths for the new segment
       base_normal: (np.array) Current base normal vector (global)
       base_pos   : (np.array) Current base position (global)
       
    Description:
       Imagine a segment of robot where the base was initially fixed.
       The end-effector (tip) reaches a new (fixed) position.
       Now, new actuator lengths (q_meas_new) are given that specify the
       displacement from the (new) base to the (fixed) end-effector.
       This function computes that displacement using the same kinematic
       (constant curvature) model, then rotates it from a canonical base frame
       (with normal [0,0,1]) into the global frame using the current base_normal.
       Finally, it updates the base position as:
       
           new_base_pos = eff_pos - (rotated displacement vector)
       
       and updates the base normal to reflect the new segment's orientation.
    '''
    # Compute the segment transformation (as if base were at origin
    # with canonical orientation [0,0,1]) using the new actuator lengths.
    seg = solve_end_effector(q_meas_new)
    if seg is None:
        # If no solution, do not change base
        return base_pos, base_normal
    # seg returns: (x_new, y_new, z_new, phi_new, k_new, theta_new, new_seg_normal)
    seg_disp = np.array([seg[0], seg[1], seg[2]])  # displacement from base to tip in canonical frame
    new_seg_normal = seg[6]  # new segment's normal (in canonical frame, i.e. relative to [0,0,1])
    
    # Build a rotation matrix that rotates the canonical base normal ([0,0,1]) into the current base_normal.
    def rotation_from_a_to_b(a, b):
        a = a / np.linalg.norm(a)
        b = b / np.linalg.norm(b)
        v = np.cross(a, b)
        c = np.dot(a, b)
        if np.linalg.norm(v) < 1e-9:
            return np.eye(3)
        s = np.linalg.norm(v)
        vx = np.array([[0, -v[2], v[1]],
                       [v[2], 0, -v[0]],
                       [-v[1], v[0], 0]])
        R = np.eye(3) + vx + vx @ vx * ((1 - c) / (s**2))
        return R

    # Compute the rotation from the canonical frame ([0,0,1]) to the current base_normal.
    R_base = rotation_from_a_to_b(np.array([0,0,1]), base_normal)
    # Rotate the segment displacement into the global frame.
    seg_disp_global = R_base @ seg_disp

    # Update the base: the new base should be shifted from the current end-effector position
    # by the segment displacement vector.
    new_base_pos = eff_pos - seg_disp_global

    # Also update the base normal by rotating the canonical new segment normal.
    new_base_normal = R_base @ new_seg_normal

    return new_base_pos, new_base_normal

def main():
    plt.ion()
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')

    # Plot the origin in red
    ax.scatter(0, 0, 0, c='red', s=80, label='Origin')
    ax.legend()
    plt.draw()
    plt.pause(0.001)

    print("Enter actuator lengths q1, q2, q3 separated by spaces (or type 'exit' to quit):")
    while True:
        user_input = input("q1 q2 q3: ")
        if user_input.lower() in ['exit', 'quit']:
            break
        try:
            q_values = [float(val) for val in user_input.split()]
            if len(q_values) != 3:
                print("Please enter exactly three numbers separated by spaces.")
                continue
        except ValueError:
            print("Invalid input. Please enter numeric values for q1, q2, q3.")
            continue

        sol = solve_end_effector(q_values)
        if sol is None:
            print("Could not compute a solution for the given actuator lengths.")
            continue

        x, y, z, phi, k_eff, theta_eff, ee_normal = sol
        print(f"End–effector position: x={x:.4f}, y={y:.4f}, z={z:.4f}")
        print(f"End–effector normal vector: {ee_normal}")

        # Plot the end-effector as a blue point
        ax.scatter(x, y, z, c='blue', s=60)
        # Plot the normal vector using quiver
        plot_normal_vector(ax, np.array([x, y, z]), ee_normal, length=20, color='green')
        # Plot the constant curvature arc (backbone) in yellow
        plot_constant_curvature_arc(ax, phi, k_eff, theta_eff, (z - 0),num_points=50,color='yellow')

        # Update the axis so that all points are visible with equal aspect ratio
        set_axes_equal(ax)
        plt.draw()
        plt.pause(0.001)

    plt.ioff()
    plt.show()

if __name__ == "__main__":
    main()
