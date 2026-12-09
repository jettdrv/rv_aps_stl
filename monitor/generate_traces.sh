#!/bin/bash 

declare -i  count
count=1

for i in {1..9}; do
    python event_generator.py ../experiments/raw_log/adults/adult#00$i.csv --output=./traces_adults/adult#00$i
    python event_generator.py ../experiments/raw_log/adolescents/adolescent#00$i.csv --output=./traces_adolescents/adolescent#00$i
    python event_generator.py ../experiments/raw_log/children/child#00$i.csv --output=./traces_children/child#00$i
done


python event_generator.py ../experiments/raw_log/adults/adult#010.csv --output=./traces_adults/adult#010

python event_generator.py ../experiments/raw_log/adolescents/adolescent#010.csv --output=./traces_adolescents/adolescent#010

python event_generator.py ../experiments/raw_log/children/child#010.csv --output=./traces_children/child#010




