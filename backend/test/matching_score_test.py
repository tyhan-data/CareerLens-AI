
from backend.services.matching_score import compute_match_score
from backend.test.resume_test import resume_result
from backend.test.jd_test import result as job_result


# Run matching
matching_result = compute_match_score(
    resume_data=resume_result,
    job_data=job_result,
)

# Show output only here
print(matching_result.model_dump())
