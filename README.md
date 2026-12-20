# Customer purchase analysis | 2025

Open dashboards/Purchase_Overview.xlsx for a summary, exact breakdowns and filterable detail. The workbook is a snapshot rebuilt by Python. Filtering Records affects that sheet only.

## Findings

Across 10,000 purchases in five countries, the total was 3,248,277.55. The mean of 324.83 exceeded the median of 208.65. The 470 purchases above 1,000 accounted for 22.99% of the total. Report the median alongside the mean to describe a typical purchase.

Canada contributed 33.99% of the total from 3,422 customers. Its average of 322.67 was slightly below the overall mean. Germany had the highest average at 346.77 across 1,005 customers. Canada's lead reflects volume. August led January by only 109.96, so this single year offers little evidence for a recurring August peak.

The file gives no currency. Comparisons assume common units. Confirm currency and synthetic provenance before interpreting results or sharing names. The supplied CSV matches the requested structure. Its generation in Mockaroo cannot be independently verified.

## Run on Windows

Extract the whole ZIP. Open PowerShell in the project folder containing this README. Use Python 3.11 or newer. Close the workbook before rebuilding.

~~~powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\run.py
.\.venv\Scripts\python.exe scripts\test_pipeline.py
~~~

For a guided walkthrough, install JupyterLab with the same Python using -m pip install jupyterlab and launch with -m jupyterlab. Open notebooks/Analysis.ipynb and run all cells. No batches folder is needed.

## Implementation by rubric step

1. The unchanged data/raw/dataset.csv contains CustomerID, Name, Age, PurchaseAmount, Country and Date. The notebook displays the source and checks dimensions.
2. The storage CSV mirrors the six source fields. All derived data lives in data/cleaned.
3. scripts/run.py normalizes headers, trims names and countries, parses numbers and dates, and checks for row loss after removing blanks and duplicates. Any loss blocks publication for investigation.
4. Age bands follow the assignment exactly. Teen covers 1–18, Young Adult 19–35, Adult 36–50 and Senior 51–100. Positive purchase amounts have inclusive upper limits of 100, 500, 1,000 and 5,000 for Low, Medium, High and VIP respectively. A many-to-one calendar join adds sortable month and quarter without multiplying purchases.
5. Schema, completeness, ID uniqueness, ranges, precision and join coverage are checked before loading. Tests inject invalid ages, IDs and amounts into temporary copies and verify the prior database survives.
6. SQLite stores integer hundredths to avoid rounding errors. The analytics view restores source units. Each field is checked against the transformed data before export to dataset_final.csv. The source is retained for full rebuilds.
7. See sql/schema.sql and the editable diagrams/model.drawio. A purchase represents one observation per customer. Customer ID is both the purchase key and a customer reference. Many purchases share one calendar date. Future repeated purchases require a separate transaction key.

![Relationships](diagrams/model.png)

8. To register a daily 8 AM local task on Windows, run the following once from PowerShell after setup. The task uses the current user session. Keep the project in place.

~~~powershell
.\scripts\schedule.ps1
Start-ScheduledTask -TaskName CustomerPurchaseCapstone
Get-ScheduledTaskInfo -TaskName CustomerPurchaseCapstone
Get-Content logs\pipeline.log -Tail 15
~~~

9. After execution confirm a zero result and a fresh SUCCESS entry. Logs record start, checks, duration and failure traceback. Correct source errors or close a locked workbook and rerun after failure. Use only outputs from a successful run.
10. Excel follows the Windows option in Step 10. The dashboard compares monthly and country totals, age group means and purchase band counts. The rubric also mentions Tableau or Power BI.
11. Local commits are preserved in history.bundle in the ZIP root. From the extracted parent folder restore them with the following commands. Create an empty GitHub repository first and replace YOUR_USERNAME. Confirm the data can be shared before pushing.

~~~powershell
git clone history.bundle capstone-project
cd capstone-project
git remote set-url origin https://github.com/YOUR_USERNAME/capstone-project.git
git push -u origin main
~~~

Verify instructor access and submit the repository URL through Canvas. Registration, remote publishing and submission remain pending.
