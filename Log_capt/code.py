import subprocess

print("=== Log Capturing & Event Correlation (macOS) ===\n")

def run(cmd):
    return subprocess.getoutput(cmd)

users = run("who")
print(f"Logged-in Users:\n{users if users else 'No active users'}\n")

boot = run("uptime -s")
print(f"System Boot Time: {boot}\n")

failed = run("log show --predicate 'eventMessage CONTAINS \"Failed password\"' --last 1d")
failed_count = failed.count("Failed password")
print(f"Failed Login Attempts (24h): {failed_count}")

success = run("log show --predicate 'eventMessage CONTAINS \"session opened\"' --last 1d")
success_count = success.count("session opened")
print(f"Successful Logins (24h): {success_count}")

print("\n=== Event Correlation Result ===")

if failed_count > 3 and success_count >= 1:
    print("⚠️ Possible brute-force attack detected!")
elif failed_count > 5:
    print("⚠️ High number of failed login attempts!")
elif success_count >= 1 and failed_count == 0:
    print("✅ Normal activity — successful logins without failures.")
else:
    print("ℹ️ No suspicious patterns detected.")