import bpy

# Main Settings
lineWidth = 3
geometryCollectionName = "Geometry"
lineDarkness = 0.004 # 0 is pure black, 1 is white

# More Work Settings
addThicknessTaper = False # WARNING Will not look good without manually adjusting the thickness modifier custom curve graph
addOpacityTaper = False # WARNING Will not look good without manually adjusting the opacity modifier custom curve graph

def add_lineart_stroke(name,thickness = lineWidth, allowThicknessTaper = True, allowOpacityTaper = True):
    bpy.ops.object.grease_pencil_add(type='EMPTY', align='WORLD', location=(0, 0, 0), scale=(1, 1, 1))
    lineObj = bpy.context.object
    
    bpy.ops.object.modifier_add(type='LINEART')
    modifier =  lineObj.modifiers["Lineart"]
    modifier.source_collection = bpy.data.collections[geometryCollectionName]
    modifier.target_layer = "Layer"
    modifier.target_material = bpy.data.materials[bpy.context.object.active_material.name]
    bpy.context.object.active_material.grease_pencil.color = (lineDarkness,lineDarkness,lineDarkness, 1)

    modifier.use_contour = False
    modifier.use_crease = False
    modifier.use_intersection = False
    modifier.use_edge_mark = False
    modifier.use_loose = False
    modifier.use_material = False
    modifier.thickness = thickness 
    
    if addThicknessTaper and allowThicknessTaper:
        bpy.ops.object.modifier_add(type='GREASE_PENCIL_THICKNESS')
        bpy.context.object.modifiers["Thickness"].use_custom_curve = True
        bpy.context.object.modifiers["Thickness"].thickness_factor = 3
        modifier.thickness = round(thickness/3) 

    if addOpacityTaper and allowOpacityTaper:
        bpy.ops.object.modifier_add(type='GREASE_PENCIL_OPACITY')
        bpy.context.object.modifiers["Opacity"].use_custom_curve = True

    for collection in lineObj.users_collection:
        collection.objects.unlink(lineObj)

    lineartCollection.objects.link(lineObj)

    bpy.context.object.name = name

    
    return lineObj, modifier

lineartCollection = bpy.data.collections.new("quick-lineart")
bpy.context.scene.collection.children.link(lineartCollection)

# Create silhouette grease pencil
lineObj, modifier = add_lineart_stroke("silhouette-lineart",lineWidth,False,False)
modifier.use_contour = True
modifier.silhouette_filtering = 'GROUP'

# Create contour grease pencil
lineObj, modifier = add_lineart_stroke("contour-lineart",round(lineWidth*0.7))
modifier.use_contour = True
modifier.silhouette_filtering = 'NONE'

# Create inside grease pencil
lineObj, modifier = add_lineart_stroke("inside-lineart", round(lineWidth*0.2))
modifier.use_crease = True
modifier.use_intersection = True

# Create material grease pencil
lineObj, modifier = add_lineart_stroke("material-lineart", round(lineWidth*0.4))
modifier.use_material = True

bpy.ops.object.select_all(action='DESELECT')

# Switch to camera view
area_type = 'VIEW_3D'
areas  = [area for area in bpy.context.window.screen.areas if area.type == area_type]

with bpy.context.temp_override(
    window=bpy.context.window,
    area=areas[0],
    region=[region for region in areas[0].regions if region.type == 'WINDOW'][0],
    screen=bpy.context.window.screen
):
    print()
    if bpy.context.space_data.region_3d.view_perspective != 'CAMERA':
        bpy.ops.view3d.view_camera()
        bpy.ops.view3d.view_center_camera()