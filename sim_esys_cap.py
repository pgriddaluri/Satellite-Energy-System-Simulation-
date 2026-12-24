# sim_esys_cap.py
#
# Usage: python3 sim_esys_cap.py sa_m2 eff vmp c_f esr_ohm q0_c p_on_w vhi vlo dt_s dur_s log_dir
# Simulates a small-satellite energy system that harvests solar energy and buffers
# the energy in a capacitor.
#
# Parameters:
# sa_m2 : active solar cell surface area (m^2)
# eff : solar cell efficiency (0.0 to 1.0)
# vmp : solar array maximum power voltage (V)
# c_f : energy buffer capacitance (F)
# esr_ohm : capacitor effective series resistance (ohm)
# q0_c : initial charge of capacitor (C)
# p_on_w : power draw during operation (W)
# vhi : voltage threshold for power on (V)
# vlo : voltage threshold for power off (V)
# dt_s : simulation time step in seconds (s)
# dur_s : simulation duration in seconds (s)
# log_dir : directory for writing log files
#
# Output:
# Three log files: log-node-v.csv, log-buff-v.csv, and log-states.csv
#
# Written by Pranav Griddaluri
# Other contributors: None

import sys
import os
import csv
import math

# Constants
IRR_W_P_M2 = 1366.1

# helper functions
def calc_solar_current(irr_w_m2, sa_m2, eff, vmp):
    return (irr_w_m2 * sa_m2 * eff) / vmp

def calc_node_discr(q_c, c_f, i_a, esr_ohm, power_w):
    return ((q_c / c_f) + i_a * esr_ohm)**2 - 4.0 * power_w * esr_ohm

def calc_node_voltage(disc, q_c, c_f, i_a, esr_ohm):
    return ((q_c / c_f) + i_a * esr_ohm + math.sqrt(disc)) / 2.0

def main():
    # Parse script arguments
    if len(sys.argv) != 13:
        print('Usage: python3 sim_esys_cap.py sa_m2 eff vmp c_f esr_ohm q0_c p_on_w vhi vlo dt_s dur_s log_dir')
        sys.exit()

    sa_m2 = float(sys.argv[1])
    eff = float(sys.argv[2])
    vmp = float(sys.argv[3])
    c_f = float(sys.argv[4])
    esr_ohm = float(sys.argv[5])
    q0_c = float(sys.argv[6])
    p_on_w = float(sys.argv[7])
    vhi = float(sys.argv[8])
    vlo = float(sys.argv[9])
    dt_s = float(sys.argv[10])
    dur_s = float(sys.argv[11])
    log_dir = sys.argv[12]

    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # initial values
    t_s = 0.0
    imp_a = calc_solar_current(IRR_W_P_M2, sa_m2, eff, vmp)
    i1_a = imp_a
    qt_c = q0_c
    p_mode_w = 0.0

    
    node_discr = calc_node_discr(qt_c, c_f, i1_a, esr_ohm, p_mode_w)
    if node_discr < 0.0:
        p_mode_w = 0.0
        node_discr = calc_node_discr(qt_c, c_f, i1_a, esr_ohm, p_mode_w)

    
    node_v = calc_node_voltage(node_discr, qt_c, c_f, i1_a, esr_ohm)

    
    if vmp <= node_v and i1_a > 0.0:
        i1_a = 0.0

    
    if node_v <= vlo and p_mode_w != 0.0:
        p_mode_w = 0.0

    
    log_node_v = [[t_s, node_v]]
    log_buff_v = [[t_s, qt_c / c_f]]
    log_states = [[t_s, 'OFF']]

    
    while log_node_v[-1][0] < dur_s:
        # Update time:
        t_s += dt_s

        
        i3_a = p_mode_w / node_v

        
        qt_c += (i1_a - i3_a) * dt_s
        if qt_c < 0.0:
            qt_c = 0.0

        
        i1_a = calc_solar_current(IRR_W_P_M2, sa_m2, eff, vmp)

        
        if p_mode_w == 0.0 and node_v >= vhi:
            p_mode_w = p_on_w
            log_states.append([t_s, 'VHI'])

        
        node_discr = calc_node_discr(qt_c, c_f, i1_a, esr_ohm, p_mode_w)
        if node_discr < 0.0:
            p_mode_w = 0.0
            node_discr = calc_node_discr(qt_c, c_f, i1_a, esr_ohm, p_mode_w)
            log_states.append([t_s, 'power too high'])

        
        node_v = calc_node_voltage(node_discr, qt_c, c_f, i1_a, esr_ohm)
        if vmp <= node_v and i1_a > 0.0:
            i1_a = 0.0
            log_states.append([t_s, 'node voltage too high'])

        if node_v <= vlo and p_mode_w != 0.0:
            p_mode_w = 0.0
            log_states.append([t_s, 'VLO'])

        
        log_node_v.append([t_s, node_v])
        log_buff_v.append([t_s, qt_c / c_f])

    
    with open(os.path.join(log_dir, 'log-node-v.csv'), mode='w', newline='') as ofile:
        csvwriter = csv.writer(ofile)
        csvwriter.writerow(['t_s', 'Node Voltage (V)'])
        for e in log_node_v:
            csvwriter.writerow(['{:.9f}'.format(e[0]), '{:.9f}'.format(e[1])])

    
    with open(os.path.join(log_dir, 'log-buff-v.csv'), mode='w', newline='') as ofile:
        csvwriter = csv.writer(ofile)
        csvwriter.writerow(['t_s', 'Buffer Voltage (V)'])
        for e in log_buff_v:
            csvwriter.writerow(['{:.9f}'.format(e[0]), '{:.9f}'.format(e[1])])

    
    with open(os.path.join(log_dir, 'log-states.csv'), mode='w', newline='') as ofile:
        csvwriter = csv.writer(ofile)
        csvwriter.writerow(['t_s', 'State'])
        for e in log_states:
            csvwriter.writerow(['{:.9f}'.format(e[0]), e[1]])

if __name__ == '__main__':
    main()