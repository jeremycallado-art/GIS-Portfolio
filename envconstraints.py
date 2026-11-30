import arcpy
import os

#project setup

aprx = arcpy.mp.ArcGISProject("CURRENT")
m = aprx.activeMap
gdb = aprx.defaultGeodatabase



#settings
#define layers and buffer distances

study_name = "StudyArea_AdelaideHills_MGA54"
veg_name = "NativeVeg_AdelaideHills_MGA54"
water_name = "Watercourses_AdelaideHills_MGA54"
flood_name = "FloodHazard_AdelaideHills_MGA54"

veg_distance = 100
water_distance = 50

#get_layer function

def get_layer(layer_name):
  matches = m.listLayers(layer_name)

  if len(matches) == 0:
      print("Layer not found:", layer_name)
      return None

  print("Found:", layer_name)
  return matches[0]


#functions
#function to delete outputs

def delete_if_exists(dataset):
  if arcpy.Exists(dataset):
      arcpy.management.Delete(dataset)
      print("Deleted old output:", dataset)



#buffer + clip function

def buffer_and_clip(layer_name, distance, output_prefix, study_fc):

  layer = get_layer(layer_name)

  if layer is None:
      return None

  input_fc = layer.dataSource

  buffer_fc = os.path.join(
      gdb,
      f"{output_prefix}_{distance}m_Buffer_Python"
  )

  constraint_fc = os.path.join(
      gdb,
      f"{output_prefix}_{distance}m_Constraint_Python"
  )

  delete_if_exists(buffer_fc)
  delete_if_exists(constraint_fc)

  print("Buffering:", layer_name)

  arcpy.analysis.Buffer(
      input_fc,
      buffer_fc,
      f"{distance} Meters",
      dissolve_option="ALL"
  )

  print("Clipping:", layer_name)

  arcpy.analysis.Clip(
      buffer_fc,
      study_fc,
      constraint_fc
  )

  print("Complete:", constraint_fc)

  return constraint_fc


#constraint scoring function

def add_constraint_field(dataset, output_field, source_fid):

  field_names = [
      field.name
      for field in arcpy.ListFields(dataset)
  ]

  if output_field not in field_names:
      arcpy.management.AddField(
          dataset,
          output_field,
          "SHORT"
      )

  arcpy.management.CalculateField(
      dataset,
      output_field,
      f"1 if !{source_fid}! != -1 else 0",
      "PYTHON3"
  )

  print("Calculated:", output_field)


#score calculation function

def calculate_total_score(dataset):

  field_names = [
      field.name
      for field in arcpy.ListFields(dataset)
  ]

  if "ConstraintScore" not in field_names:
      arcpy.management.AddField(
          dataset,
          "ConstraintScore",
          "SHORT"
      )

  arcpy.management.CalculateField(
      dataset,
      "ConstraintScore",
      "!Veg_C! + !Water_C! + !Flood_C!",
      "PYTHON3"
  )

  print("Constraint score calculated")


#area summary function

def calculate_area(dataset):

  fields = [
      field.name
      for field in arcpy.ListFields(dataset)
  ]

  if "Area_ha" not in fields:
      arcpy.management.AddField(
          dataset,
          "Area_ha",
          "DOUBLE"
      )

  arcpy.management.CalculateGeometryAttributes(
      dataset,
      [["Area_ha", "AREA"]],
      area_unit="HECTARES"
  )



#workflow recreated in arcPy

try:
    print("Starting analysis")
    
    study_layer = get_layer(study_name)
    
    if study_layer is None:
        raise ValueError("Study area layer could not be found")
    
    study_fc = study_layer.dataSource
    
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
    
    
    flood_layer = get_layer(flood_name)
    
    if flood_layer is None:
        raise ValueError("Flood hazard layer could not be found")
    
    flood_fc = flood_layer.dataSource
    
    
    union_fc = os.path.join(
        gdb,
        "EnvironmentalConstraint_Union_Python"
    )
    
    
    delete_if_exists(union_fc)
    
    
    union_inputs = [
        study_fc,
        veg_constraint,
        water_constraint,
        flood_fc
    ]
    
    arcpy.analysis.Union(
        union_inputs,
        union_fc,
        "ALL"
    )
    
    print("Union complete")

  
    print("Analysis complete")

except Exception as e:
    print("Analysis failed")
    print(e)
    print(arcpy.GetMessages())
