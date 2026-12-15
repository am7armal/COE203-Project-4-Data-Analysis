import subprocess
import sys

def run_step(script_name):
    print(f"\n========== Running {script_name} ==========")
    subprocess.run(
        [sys.executable, script_name],
        check=True
    )

def main():
    try:
        # Step 1: Clean data and create database and Parquet
        run_step("clean.py")

        # Step 2: Perform statistical analysis
        run_step("analysis.py")

        # Step 3: Generate visualizations
        run_step("visualizations.py")

        print("\n========== PIPELINE COMPLETED ==========")
        print("Starting the dashboard...")

        # Step 4: Launch the graphical dashboard
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", "app.py"],
            check=True
        )

    except subprocess.CalledProcessError as error:
        print(f"\nPipeline failed while running: {error.cmd}")
        sys.exit(error.returncode)

if __name__ == "__main__":
    main()