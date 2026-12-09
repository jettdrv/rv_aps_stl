import json
import argparse
import rtamt
import math
import matplotlib.pyplot as plt
import numpy as np
import os
import matplotlib
import pandas as pd
import re

if not os.path.exists('grafici'):
    os.makedirs('grafici')


def expand_step_post(t, v):
    t = np.asarray(t, dtype=float)
    v = np.asarray(v, dtype=float)
    if len(t) == 0:
        return t, v
    if len(t) == 1:
        return t, v

    t_step = []
    v_step = []
    for i in range(len(t) - 1):
        t_step.extend([t[i], t[i + 1]])
        v_step.extend([v[i], v[i]])

    t_step.append(t[-1])
    v_step.append(v[-1])
    return np.array(t_step), np.array(v_step)



def graph_results_cgm(time, cgm, bg, robustness, req_name, error=20):

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True, gridspec_kw={'height_ratios': [2, 1]})

    if req_name == 'CGM-1' or req_name == 'CGM-2':
        ax1.plot(time, cgm, '.', color='blue', markersize=3.5, alpha=0.85, label='CGM Samples')
    else:
    # cgm e bg
        ax1.plot(time, bg, label='Blood Glucose (BG)', color='black', linewidth=1.5)
        ax1.plot(time, cgm, label='CGM Sensor', color='blue', linestyle='--', alpha=0.8)

    ax1.set_ylabel('Glucose (mg/dL)')
    ax1.set_title(f'CGM trace and robustness for: {req_name}')
    ax1.axhline(y=400, color="red", linestyle="--", linewidth=1.5, label="Max CGM acceptable")
    ax1.axhline(y=40, color="red", linestyle="--", linewidth=1.5, label="Min CGM acceptable")
    ax1.legend(loc='upper right')
    ax1.grid(True, alpha=0.3)

    # STL robustness

    t_rob = [r[0] for r in robustness]
    v_rob = [r[1] for r in robustness]
    v_arr = np.array(v_rob)

    t_s, v_s = expand_step_post(t_rob, v_arr)

    ax2.plot(t_s, v_s, color='purple', label='STL Robustness', linewidth=1.5)
    ax2.axhline(0, color='black', linestyle='-', linewidth=1, alpha=0.7)

    ax2.fill_between(
        t_s, v_s, 0,
        where=(v_s < 0),
        color='red', alpha=0.3, interpolate=False, label='Violation (< 0)'
    )
    ax2.fill_between(
        t_s, v_s, 0,
        where=(v_s >= 0),
        color='green', alpha=0.1, interpolate=False, label='Satisfied (>= 0)'
    )
    
    ax2.set_ylabel('Robustness Value')
    ax2.set_xlabel('Time (min)')
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc='upper right')

    plt.tight_layout()
    plt.show()
    plt.close()

def graph_results_lgs(time, cho, insulin, lgs_active, robustness, req_name):

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 8), sharex=True, gridspec_kw={'height_ratios': [1, 2]})

    ax1.set_title(f'Validation & Robustness Trace for: {req_name}')

    #pannello insulina e lgs
    ax1.plot(time, insulin, label="Insulin delivery", color="green", linewidth=2)
    ax1.plot(time, lgs_active, label="LGS activation", color="red", linewidth=2)
    ax1.bar(time, cho, width=0.1, color='tab:blue', label="Meal intake")
    ax1.set_ylabel('Units of insulin per minute (U/min)')
    ax1.legend(loc='right')
    ax1.grid(True, alpha=0.3)

    # STL robustness
    t_rob = [r[0] for r in robustness]
    v_rob = [r[1] for r in robustness]
    v_arr = np.array(v_rob)

    t_s, v_s = expand_step_post(t_rob, v_arr)

    ax2.plot(t_s, v_s, color='purple', label='STL Robustness', linewidth=1.5)
    ax2.axhline(0, color='black', linestyle='-', linewidth=1, alpha=0.7, label='Zero Threshold')

    ax2.fill_between(
        t_s, v_s, 0,
        where=(v_s < 0),
        color='red', alpha=0.3, interpolate=False, label='Violation (< 0)'
    )
    ax2.fill_between(
        t_s, v_s, 0,
        where=(v_s >= 0),
        color='green', alpha=0.1, interpolate=False, label='Satisfied (>= 0)'
    )

    viol_mask = v_arr < 0
    
    if np.any(viol_mask):
        ax2.scatter(
            np.asarray(t_rob)[viol_mask],
            v_arr[viol_mask],
            color='red',
             marker='x',
            s=45,
            zorder=5,
            label='Violation Point'
        )
    ax2.set_ylabel('Robustness Value')
    ax2.set_xlabel('Time (min)')
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc='upper right')

    plt.tight_layout()
    plt.show()
    plt.close()


#funzione di servizio per il salvataggio dei risultati

def process_results(name, robustness, results):

    violations = [{'time': t, 'robustness': r} for t, r in robustness if r < 0]
    n_violations = len(violations)
    

    results[name] = {
        "full_trace": robustness,
        "violation_count": n_violations,
        "pass": n_violations == 0,
        "violations_details": violations 
    }


#funzione di servizio per la stampa dei risultati formattati in una tabella
def print_results(results):
    print("\n" + "="*100)
    print(f"{'SPECIFICATION':<25} | {'EVALUATION':<25} | {'DETAILS'}")
    print("-"*100)
    
    for name, data in results.items():
        if data["pass"] is None:
            status = "NOT VERIFIABLE"
            
        elif data["pass"]:
            status ="PASS"
        else:
            status = "FAIL"
        
        if "lower_bound" in data:
            lb = "n/a" if data['lower_bound'] is None else f"{data['lower_bound']:.4f}" 
            dettagli = f"LB: {lb} (Threshold: {data['threshold']}) | N: {data['n_total']}"
        else:
            dettagli = f"Violations: {data['violation_count']}, {data['violations_details']}"
            
        print(f"{name:<25} | {status:<25} | {dettagli}")
    
    print("="*100 + "\n")





#funzione per valutare le specifiche esprimibili in STL. 
#ritorna una lista di violazioni con il relativo tempo e robustezza

def evaluate_spec(name, formula, signals, time, mode, sample_time=5):
    if mode=='dense':
        return evaluate_spec_dense(name, formula, signals, time, sample_time)

    elif mode =='discrete':
        return evaluate_spec_discrete(name, formula, signals, time, sample_time)
    else:
        raise ValueError("Usa 'dense' o 'discrete' ")

#specifiche tempo discreto
def evaluate_spec_discrete(name, formula, signals, time, sample_time=5):
    spec = rtamt.StlDiscreteTimeSpecification()
    
    spec.name=name
    for var in signals.keys():
        spec.declare_var(var, 'float')
    spec.spec = formula
    spec.sampling_period = (sample_time * 60, 's', 0.1)
    spec.parse()

    dataset = {'time': time}
    for var, value in signals.items():
        dataset[var] = value

    robustness = spec.evaluate(dataset)
    return robustness

#specifiche tempo denso
def evaluate_spec_dense(name, formula, signals, time, sample_time):
    spec = rtamt.StlDenseTimeSpecification()
    spec.name=name
    for var in signals.keys():
        spec.declare_var(var, 'float')
    spec.spec = formula
    spec.parse()
    

    args=[]
    for var, values in signals.items():
        args.append([var, list(zip(time, values))])

    robustness = spec.evaluate(*args)
    
    return robustness


#using wilson interval
def calculate_lower_bound(success, total):
    if total == 0:
        return float('nan')
    p= success / total
    z = 1.645 #95% one sided
    centre = p + z**2/ (2*total)
    margin = z *(p * ( 1 - p )/ total + z**2 / (4 * total**2))**0.5
    return ((centre - margin) / (1 + z ** 2/ total))

def verify_clinical_req(name, robustness, filter, threshold, results, time, cgm, bg, error=20):
    n_total = 0 
    n_success = 0

    for i in range(len(robustness)):
        if filter[i]:
            n_total+=1
            if robustness[i][1] >= 0:
                n_success += 1
    lb = calculate_lower_bound(n_success, n_total)
    if n_total == 0 or  math.isnan(lb):
        passed = None
        lb = None
    else:
        passed = bool(lb >= threshold)
        lb = round(lb, 4)

    results[name] = {
        "full_trace": robustness,
        "n_total": n_total,
        "n_success": n_success,
        "lower_bound": lb,
        "threshold": threshold,
        "pass": passed
    }


#-------------------------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('filename')
    parser.add_argument('-t', '--time', type=int, default=5, help='Intervallo di campionamento, default 5 minuti')
    parser.add_argument('-b', '--bodyweight', type=float, default=111.1, help='Peso del paziente')
    parser.add_argument('-T', '--target', type=float, default=147.0, help='BG target')
    parser.add_argument('-r', '--cr', type=float, default=8, help='Rapporto insulina/carboidrati')
    parser.add_argument('-f', '--cf', type=float, default=9.21276345633, help='Fattore di correzione')
    parser.add_argument('-d', '--tdi', type=float, default=57.86877688, help='Dose giornaliera totale di insulina')
    parser.add_argument('-u', '--u2ss', type=float, default=1.23270240324, help='Concentrazione di insulina allo stato stazionario')
    parser.add_argument('-o', '--output', default='results', help='Nome del file di output per i risultati')

    args = parser.parse_args()

    sample_time = args.time


    events=[]
    with open(args.filename, 'r') as f:
        events=json.load(f)  

    #creazione dei segnali tramite un dizionario

    REAL_FIELDS = ['cgm', 'bg', 'cho', 'insulin', 'roc', 'real_roc', 'cgm_predicted']
    FLOAT_FIELDS = ['alarm_delay', 'alarm_hypo', 'alarm_out_of_range', 'lgs_active']
    time = [e['time_min'] for e in events]
    signals = {name: [e[name] for e in events] for name in REAL_FIELDS}
    signals.update({name: [float(e[name]) for e in events] for name in FLOAT_FIELDS})
    signals['timestamp'] = time
    #ins = signals['insulin']
    #signals['insulin'] = ins[1:] + [ins[-1]]

    #calcolo l'insulina basale
    basal=(args.u2ss  * args.bodyweight / 6000)
    signals['basal'] = [float(basal)] * len(events)

    #calcolo boli insulinici
    bolus_list = []
    for e in events:
        current_cho=e['cho']
        current_glucose=e['cgm']
        if current_cho > 0:
            bolus = (((current_cho * args.time) / args.cr + (current_glucose > args.target) *(current_glucose - args.target) / args.cf) ) / args.time # unit: U/min
            bolus_list.append(float(bolus))
        else:
            bolus_list.append(0.0)

    bolus_delay = [0.0] + bolus_list[:-1]
    signals['bolus'] = bolus_delay

    cgm_vals = signals['cgm']
    if len(cgm_vals) > 0:
        signals['cgm_prev'] = [float(cgm_vals[0])] + [float(x) for x in cgm_vals[:-1]]
    else:
        signals['cgm_prev'] = []

    
    results = {}

    #-----------Lettura specifiche da file----------------------

    df = pd.read_csv('specifications.csv')
    sig_df = pd.DataFrame(signals)

    total_robustness = {}
    for row in df.itertuples():
        used = {k:v for k, v in signals.items()
                if re.search(rf'\b{k}\b', row.formula)}
        
        robustness = evaluate_spec(
                name= row.name,
                formula=row.formula,
                signals = used,
                time = time,
                mode = row.mode,
                sample_time= sample_time
            )
        total_robustness[row.name]=robustness
        if row.evaluation == 'accuracy':
            mask=sig_df.eval(row.interval).to_numpy()
            verify_clinical_req(row.name, robustness, mask, row.LCB, results, time,  signals['cgm'], signals['bg'], row.error)
        else:
            process_results(row.name, robustness, results)
            #if re.search(r'I_P', row.name):
            #    graph_results_lgs(time, signals["cho"], signals["insulin"], signals["lgs_active"], robustness, row.name)
            #elif re.search(r'CGM', row.name):
            #    graph_results_cgm(time, signals["cgm"], signals["bg"],robustness, row.name )
        
            

    print_results(results)
    

    #make_plots(df, total_robustness, results, signals, time, outdir='./figures')

    # ---Salvataggio risultati--------------------------------------
    with open(f'{args.output}.json', 'w') as f:
        json.dump(results, f, indent=4)


    
if __name__ == '__main__':
    main()