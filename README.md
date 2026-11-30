# GIS-Portfolio

# Data sources

This project uses publicly available South Australian spatial datasets.

- Local Government Areas - Location SA
- Native Vegetation - Location SA
- Watercourses - Location SA
- Flood Hazard - SA Planning and Design Code
- Planning Zones - SA Planning and Design Code

All datasets were clipped to the Adelaide Hills Council study area and projected to GDA2020 / MGA Zone 54 (EPSG:7854).

# Adelaide Hills Environmental Constraint Screening

## Overview

This ArcGIS Pro project demonstrates a GIS-based environmental constraint screening analysis for the Adelaide Hills Council area in South Australia.

The analysis combines:

- native vegetation
- proximity to mapped watercourses
- flood hazard
- planning-zone context

The purpose is to demonstrate spatial analysis and automate the process via arcPy.

## Coordinate system

GDA2020 / MGA Zone 54
EPSG:7854

## Workflow

1. Import public SA Government spatial datasets
2. Clip datasets to Adelaide Hills Council
3. Project layers to GDA2020 / MGA Zone 54
4. Create:
   - 50 m watercourse buffer
   - 100 m native vegetation influence zone
5. Union environmental constraint layers
6. Calculate binary constraint fields
7. Calculate cumulative constraint score
8. Calculate area and percentage by constraint class

## Constraint scoring

| Score | Interpretation |
|---|---|
| 0 | No mapped constraints |
| 1 | One mapped constraint |
| 2 | Two overlapping constraints |
| 3 | Three overlapping constraints |

## Python / ArcPy

The analysis was first completed manually in ArcGIS Pro and then recreated using Python and ArcPy.

Key ArcPy tools include:

- Buffer
- Clip
- Union
- AddField
- CalculateField
- CalculateGeometryAttributes
- SearchCursor


## ArcPy automation

The manual analysis was subsequently recreated using ArcPy. The script
automates data preparation, buffering, clipping, polygon overlay and
constraint scoring.

### Requirements

- ArcGIS Pro with ArcPy
- The Adelaide Hills environmental constraints project open in ArcGIS Pro
- Required input layers loaded in the active map
- Input data projected to GDA2020 / MGA Zone 54 (EPSG:7854)

Example:

```python
water_constraint = buffer_and_clip(
    water_name,
    water_distance,
    "Watercourses",
    study_fc
)

veg_constraint = buffer_and_clip(
    veg_name,
    veg_distance,
    "NativeVeg",
    study_fc
)
```

The complete script is available in
`scripts/environmental_constraints.py`.
