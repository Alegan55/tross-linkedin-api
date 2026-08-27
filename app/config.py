import os
from dotenv import load_dotenv

load_dotenv()

LI_AT_COOKIE = os.getenv("LINKEDIN_LI_AT")
JSESSIONID = os.getenv("LINKEDIN_JSESSIONID")
BCOOKIE = os.getenv("LINKEDIN_BCOOKIE")
BSCOOKIE = os.getenv("LINKEDIN_BSCOOKIE")
