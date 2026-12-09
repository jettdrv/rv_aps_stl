import json, glob, math
from monitor import calculate_lower_bound

def pooled(files, spec, threshold):
    k = n = 0
    for f in files:
        r = json.load(open(f))[spec]
        k += r['n_success']; n += r['n_total']
    lb =round( calculate_lower_bound(k, n), 4)          
    ok = None if (n == 0 or math.isnan(lb)) else lb >= threshold
    return n, lb, ok

adults = sorted(glob.glob('../experiments/results/adults_results/adult#*_results.json'))   
print(pooled(adults, 'ECFR-1', 0.85)) 
print(pooled(adults, 'ECFR-2', 0.70))
print(pooled(adults, 'ECFR-3', 0.8))
print(pooled(adults, 'ECFR-4', 0.98))
print(pooled(adults, 'ECFR-5', 0.99))
print(pooled(adults, 'ECFR-6', 0.99))
print(pooled(adults, 'ECFR-7', 0.87))
print(pooled(adults, 'ECFR-10', 0.99))
print(pooled(adults, 'ECFR-11', 0.99))

print("adolescents:")

adolescents = sorted(glob.glob('../experiments/results/adolescents_results/adolescent#*_results.json'))   
print(pooled(adolescents, 'ECFR-1', 0.85)) 
print(pooled(adolescents, 'ECFR-2', 0.70))
print(pooled(adolescents, 'ECFR-3', 0.8))
print(pooled(adolescents, 'ECFR-4', 0.98))
print(pooled(adolescents, 'ECFR-5', 0.99))
print(pooled(adolescents, 'ECFR-6', 0.99))
print(pooled(adolescents, 'ECFR-7', 0.87))
print(pooled(adolescents, 'ECFR-10', 0.99))
print(pooled(adolescents, 'ECFR-11', 0.99))

print("children")
children = sorted(glob.glob('../experiments/results/children_results/child#*_results.json'))   
print(pooled(children, 'ECFR-1', 0.85)) 
print(pooled(children, 'ECFR-2', 0.70))
print(pooled(children, 'ECFR-3', 0.8))
print(pooled(children, 'ECFR-4', 0.98))
print(pooled(children, 'ECFR-5', 0.99))
print(pooled(children, 'ECFR-6', 0.99))
print(pooled(children, 'ECFR-7', 0.87))
print(pooled(children, 'ECFR-10', 0.99))
print(pooled(children, 'ECFR-11', 0.99))

print("all patients")
patients = sorted(glob.glob('../experiments/results/*/*_results.json'))   
print(pooled(patients, 'ECFR-1', 0.85)) 
print(pooled(patients, 'ECFR-2', 0.70))
print(pooled(patients, 'ECFR-3', 0.8))
print(pooled(patients, 'ECFR-4', 0.98))
print(pooled(patients, 'ECFR-5', 0.99))
print(pooled(patients, 'ECFR-6', 0.99))
print(pooled(patients, 'ECFR-7', 0.87))
print(pooled(patients, 'ECFR-10', 0.99))
print(pooled(patients, 'ECFR-11', 0.99))