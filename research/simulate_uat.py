"""Reproducible synthetic acceptance scenarios, NOT observed UAT."""
import argparse
import json
import random

SEED = 20261214
# Explicit subjective probabilities; no calibration to real participants.
GROUPS = {
    "public": (1000, ["understand", "start", "complete", "investigate", "share"],
               [.82,.62,.70,.57,.34], [.88,.76,.85,.63,.39], []),
    "engineering": (500, ["integrity","rebuild","lineage","schema","dependencies","ci","access","performance","security","maintainability"],
                    [.97,.94,.80,.58,.69,.94,.78,.55,.65,.72],
                    [.97,.94,.87,.83,.69,.94,.92,.55,.65,.76], [0,1,5]),
    "science": (500, ["hypotheses","mathematics","synthetic_data","reproduction","design","robustness","uncertainty","external_validity","interpretation","provenance"],
                [.90,.88,.82,.81,.66,.72,.49,.18,.93,.79],
                [.90,.94,.82,.81,.66,.83,.62,.18,.94,.87], [0,1,2,8]),
}

def simulate(draws, probabilities, critical, public=False, shift=0):
    p = [min(1,max(0,x+shift)) for x in probabilities]
    counts = [0]*len(p)
    verdict = dict(accepted=0, conditional=0, rejected=0)
    for row in draws:
        passed = [u < q for u,q in zip(row,p)]
        if public:
            alive = True
            for i,ok in enumerate(passed):
                alive = alive and ok
                counts[i] += int(alive)
        else:
            for i,ok in enumerate(passed):
                counts[i] += int(ok)
            total = sum(passed)
            key = "rejected"
            if all(passed[i] for i in critical):
                key = "accepted" if total >= 8 else "conditional" if total >= 6 else "rejected"
            verdict[key] += 1
    result = {"task_counts":counts,"n":len(draws)}
    if not public:
        result["verdict"] = verdict
        result["task_acceptance"] = sum(counts)/(len(draws)*len(p))
    return result

def run(seed=SEED):
    rng = random.Random(seed)
    results = {}
    for name,(n,tasks,baseline,candidate,critical) in GROUPS.items():
        draws = [[rng.random() for _ in tasks] for _ in range(n)]
        results[name] = {"tasks":tasks,"baseline_probabilities":baseline,
                         "candidate_probabilities":candidate,"critical_indices":critical,
                         "baseline":simulate(draws,baseline,critical,name=="public"),
                         "candidate":simulate(draws,candidate,critical,name=="public"),
                         "candidate_stricter":simulate(draws,candidate,critical,name=="public",-.05),
                         "candidate_favorable":simulate(draws,candidate,critical,name=="public",.05)}
    return {"seed":seed,"scope":"subjective scenario model; no real participants or empirical forecast",
            "groups":results}

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed",type=int,default=SEED)
    args=parser.parse_args()
    print(json.dumps(run(args.seed),indent=2))
