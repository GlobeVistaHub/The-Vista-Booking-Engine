import subprocess, sys, time

commands = [
    {
        "name": "Walk10StylesAr (Arabic Master)",
        "cmd": [
            "npx", "remotion", "render",
            "remotion_studio/index.tsx",
            "Walk10StylesAr",
            "out/Walk10Styles_AR_Master.mp4",
            "--concurrency=1",
            "--public-dir=scratch/empty_public"
        ]
    },
    {
        "name": "Walk10Styles (English Master)",
        "cmd": [
            "npx", "remotion", "render",
            "remotion_studio/index.tsx",
            "Walk10Styles",
            "out/Walk10Styles_EN_Master.mp4",
            "--concurrency=1",
            "--public-dir=scratch/empty_public"
        ]
    }
]

for item in commands:
    print(f"\n==========================================")
    print(f"STARTING RENDER: {item['name']}")
    print(f"COMMAND: {' '.join(item['cmd'])}")
    print(f"==========================================\n")
    t0 = time.time()
    res = subprocess.run(item['cmd'], shell=True)
    dt = time.time() - t0
    if res.returncode == 0:
        print(f"\n>>> SUCCESS: {item['name']} rendered in {dt:.1f}s <<<\n")
    else:
        print(f"\n>>> ERROR: {item['name']} failed with code {res.returncode} <<<\n")
        sys.exit(res.returncode)

print("\nALL LOSSLESS MASTERS RENDERED SUCCESSFULLY IN out/!")
