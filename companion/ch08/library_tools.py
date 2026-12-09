"""Small helpers for Willow Creek Library."""

LOAN_DAYS = 21


def days_to_finish(total_pages: int, pages_per_day: int = 25) -> int:
    days = total_pages // pages_per_day
    if total_pages % pages_per_day > 0:
        days += 1
    return days


def is_late(days_borrowed: int) -> bool:
    return days_borrowed > LOAN_DAYS


print("library_tools is loaded. Its name is:", __name__)

if __name__ == "__main__":
    print("Testing library_tools...")
    print(days_to_finish(432), "should be 18")
    print(is_late(25), "should be True")
