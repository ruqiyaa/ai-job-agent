
from db import get_candidate, get_saved_jobs
from job_analysis import evaluate_jobs


RESUME_FILENAME = "ruqiya_cv.pdf"


candidate = get_candidate(RESUME_FILENAME)

if not candidate:
    raise ValueError("Candidate not found.")

jobs = get_saved_jobs()

print("Candidate:", candidate["name"])
print("Jobs available:", len(jobs))

relevant, rejected = evaluate_jobs(
    candidate["profile"],
    jobs
)

print("\n===== RELEVANT JOBS =====")

for job in relevant:
    print(f"\n{job['title']} | {job['company']}")
    print("Source:", job["source"])
    print("Reason:", job["relevance_reason"])

print("\n===== REJECTED JOBS =====")

for job in rejected:
    print(f"\n{job['title']} | {job['company']}")
    print("Reason:", job["relevance_reason"])

print("\n===== SUMMARY =====")
print("Relevant:", len(relevant))
print("Rejected:", len(rejected))
