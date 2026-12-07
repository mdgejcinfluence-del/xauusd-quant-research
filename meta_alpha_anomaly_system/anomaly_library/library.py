"""Bibliotheque permanente des anomalies. Les rejetees restent inscrites."""
import csv, pathlib
FIELDS=["anomaly_id","name","family","mechanism","conditions","timeframes","n_obs","data_quality","detection_method","reference_hypothesis","gross_effect_bp","net_effect_bp","costs_profile","ci95","oos_result","sensitivity","dependencies","failure_conditions","risks","status","validation_date","protocol_version","data_hash","report_link"]
STATUSES={"DISCOVERED","UNDER_REVIEW","STATISTICAL_CANDIDATE","STATISTICALLY_VALIDATED","ECONOMICALLY_QUALIFIED","OOS_CONFIRMED","FORWARD_PENDING","FORWARD_CONFIRMED","REJECTED","INSUFFICIENT_DATA"}
def write_library(rows, path):
    with open(path,"w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=FIELDS); w.writeheader()
        for r in rows: w.writerow({k:r.get(k,"") for k in FIELDS})
def read_library(path):
    with open(path) as fh: return list(csv.DictReader(fh))
