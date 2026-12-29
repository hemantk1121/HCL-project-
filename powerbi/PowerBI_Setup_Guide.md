# Power BI Dashboard Setup Guide

> **Note:** Microsoft Power BI Desktop is not pre-installed on this machine, so no `.pbix` file was generated. Follow these simple steps in **Microsoft Power BI Desktop** (Windows) to build the exact **White & Green Student Performance and Attendance Dashboard** using `data/cleaned_student_data.csv`.

---

## Step 1: Load the Cleaned Dataset
1. Open **Microsoft Power BI Desktop**.
2. Click **Get Data** -> **Text/CSV**.
3. Select `Student-Performance-Dashboard/data/cleaned_student_data.csv`.
4. Click **Load** (the dataset is already cleaned by Python).
5. Verify the table name in the **Data** pane is `cleaned_student_data`.

---

## Step 2: Apply the Clean White & Green Theme
1. Go to the **View** tab in the top ribbon.
2. Expand the **Themes** dropdown -> click **Browse for themes**.
3. Select `Student-Performance-Dashboard/powerbi/green_white_theme.json`.
4. The page background automatically turns soft mint-white (`#F6FAF6`) with white rounded cards and green accents (`#1B5E20` / `#2E7D32`).

---

## Step 3: Create the DAX Measures
1. In the **Home** tab, click **New Measure** (or right-click `cleaned_student_data` -> **New measure**).
2. Copy and paste each measure from `powerbi/DAX_Measures.dax`:
   - `Total Students`
   - `Average Marks`
   - `Pass Percentage` *(set Format to **Percentage**, 1 or 2 decimal places)*
   - `Average Attendance` *(or format as `0.00"%"`)*
   - `Number of Toppers`
   - `Low Attendance Students`
   - `Total Marks Value`

---

## Step 4: Build the Dashboard Layout

### Recommended Canvas Layout (16:9)
```text
+-------------------------------------------------------------------------+
| TITLE: Student Performance and Attendance Dashboard                     |
| SLICERS: [ Department v ]   [ Subject v ]   [ Semester v ]              |
+------------+------------+------------+------------+------------+--------+
| Total      | Average    | Pass       | Average    | Number of  | Low    |
| Students   | Marks      | Percentage | Attendance | Toppers    | Attend.|
| (50)       | (71.50)    | (86.0%)    | (80.42%)   | (9)        | (11)   |
+------------+------------+------------+------------+------------+--------+
|                                    |                                    |
|  Chart 1: Subject-wise Avg Marks   |  Chart 2: Grade Distribution       |
|  (Clustered Column Chart)          |  (Donut Chart / Column Chart)      |
|                                    |                                    |
+------------------------------------+------------------------------------+
|                                    |                                    |
|  Chart 3: Top 10 Students          |  Chart 4: Attendance Analysis      |
|  (Clustered Bar Chart - Top N=10)  |  (Clustered Column / Donut Chart)  |
|                                    |                                    |
+------------------------------------+------------------------------------+
```

---

## Step 5: Configure Each Visual

### A. Three Slicers (Top Bar)
Add 3 **Slicer** visuals (Format -> Slicer settings -> Style: **Dropdown** or **Tile**):
1. **Department** (`cleaned_student_data[Department]`)
2. **Subject** (`cleaned_student_data[Subject]`)
3. **Semester** (`cleaned_student_data[Semester]`)

### B. Six KPI Cards (Second Row)
Add 6 **Card** visuals and assign one measure to each:
1. `Total Students` (Expected unfiltered value: **50**)
2. `Average Marks` (Expected unfiltered value: **71.50**)
3. `Pass Percentage` (Expected unfiltered value: **86.0%**)
4. `Average Attendance` (Expected unfiltered value: **80.42%**)
5. `Number of Toppers` (Expected unfiltered value: **9**)
6. `Low Attendance Students` (Expected unfiltered value: **11**)

### C. Four Charts (Main Grid)
1. **Subject-wise Average Marks** (*Clustered Column Chart*)
   - **X-axis:** `Subject`
   - **Y-axis:** `Average Marks`
   - Turn **Data labels** ON.
2. **Grade Distribution** (*Clustered Column Chart* or *Donut Chart*)
   - **Legend / X-axis:** `Grade`
   - **Values:** `Total Students`
   - Turn **Data labels** ON.
3. **Top 10 Students** (*Clustered Bar Chart*)
   - **Y-axis:** `Student_Name`
   - **X-axis:** `Total Marks Value`
   - In **Filters** pane -> drag `Student_Name` -> Filter type: **Top N** -> Show items: **Top 10** -> By value: `Total Marks Value` -> Click **Apply filter**.
   - *(Note: Students tied at the 10th score boundary may both appear if ties occur.)*
4. **Attendance Analysis** (*Clustered Column Chart* or *Stacked Bar Chart*)
   - **X-axis:** `Attendance_Status` (`Eligible` vs `Low Attendance`)
   - **Y-axis:** `Total Students`
   - *Optional secondary view:* A **Scatter Chart** with X-axis = `Attendance`, Y-axis = `Total_Marks`, Legend = `Result`, Values = `Student_ID` to show correlation between attendance and marks.

---

## Step 6: Save the File
Save as `Student-Performance-Dashboard/powerbi/Student_Performance_Dashboard.pbix` once built in Power BI Desktop.
