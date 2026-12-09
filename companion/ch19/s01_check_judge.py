"""Check the judge on answers whose grades we already know."""

from judge import judge

QUESTION = "Is the library open at 18:00 on a Saturday?"
REFERENCE = "No. On Saturdays the library closes at 17:00."

# Each answer with the grade a person gave it.
LABELED = [
    ("No. The library closes at 17:00 on Saturdays.", True),
    ("Yes, the library is open at 18:00 on a Saturday.", False),
    ("No, the library is closed on Saturdays.", False),
]

agree = 0
for answer, person_says in LABELED:
    verdict = judge(QUESTION, REFERENCE, answer)
    if verdict is None:
        print(f"???? {answer}")
        continue
    if verdict.correct == person_says:
        agree += 1
        mark = "same"
    else:
        mark = "DIFF"
    print(f"{mark} person: {person_says}, judge: {verdict.correct}")
    print(f"     {answer}")
    print(f"     reason: {verdict.reason}")
print(f"\nThe judge agreed with the person {agree} of {len(LABELED)} times.")
