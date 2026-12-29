"""Report held-out classifier performance for complete, non-overlapping batches."""
import argparse
import csv
from prepare import base, tasks, models, np


def performance(task, model, count):
    folder = base / "runs" / f"{task}_{model}"
    correct, areas = [], []
    done = 0
    for file in sorted(folder.glob("[0-9][0-9][0-9][0-9].npz")):
        start = int(file.stem)
        if start >= count:
            break
        if start != done:
            raise ValueError(f"Missing or overlapping repetitions in {folder} at {start}")
        with np.load(file) as batch:
            hits = batch["right"]
            if hits.ndim != 2 or hits.shape[1] != 10:
                raise ValueError(f"Expected ten outer folds in {file}")
            done += len(hits)
            correct.append(hits.sum(axis=1))
            if model in ("M1", "M2", "M3"):
                if batch["area"].shape != hits.shape:
                    raise ValueError(f"Incomplete AUROCs in {file}")
                areas.append(batch["area"].mean(axis=1))
    if done < count:
        raise ValueError(f"{folder.name}: found {done} repetitions; expected {count}")
    # Each agent contributes 10,000 runs, so overall accuracy equals balanced accuracy.
    ba = np.concatenate(correct)[:count].mean() / ((len(task)-1) * 100)
    auc = np.concatenate(areas)[:count].mean() if areas else ""
    return ba, auc


def summarize(count):
    rows = []
    for task in tasks:
        scores = {m: performance(task, m, count) for m in models}
        for m, (ba, auc) in scores.items():
            gain = ba - scores["M1"][0] if m in ("M2", "M3") else ""
            loss = scores["M3"][0] - ba if m not in ("M1", "M2", "M3") else ""
            rows.append([task, m, count, ba, auc, gain, loss])
    dest = base / "results" / f"performance_{count}.csv"
    with dest.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["task", "model", "repetitions", "BA_percent", "AUROC",
                         "gain_over_M1_pp", "loss_from_M3_pp"])
        writer.writerows(rows)
    print(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repetitions", type=int, nargs="?", default=1000)
    args = parser.parse_args()
    if not 1 <= args.repetitions <= 1000:
        parser.error("Choose a repetition count between 1 and 1000.")
    summarize(args.repetitions)
