import bpy

# SETTINGS --------------------------------------------------------------------
fileFolderPath = "C:/Users/blizw/Documents"
fileName = "tester"
lineArtCollectionName = "quick-lineart"
geometryCollectionName = "Geometry"
renderEngine = 'BLENDER_WORKBENCH' # Choose from "BLENDER_WORKBENCH", "BLENDER_EEVEE_NEXT", or "CYCLES"
# -----------------------------------------------------------------------------

# Cache previous settings
prevRenderEngine = bpy.context.scene.render.engine
prevFilePath = bpy.context.scene.render.filepath 
prevFilmTransparent = bpy.context.scene.render.film_transparent
prevFileFormat = bpy.context.scene.render.image_settings.file_format
prevColorMode = bpy.context.scene.render.image_settings.color_mode

bpy.context.scene.render.engine = renderEngine
bpy.context.scene.render.filepath = fileFolderPath + "/" + fileName + "_values.png"
bpy.context.scene.render.film_transparent = True
bpy.context.scene.render.image_settings.file_format = 'PNG'
bpy.context.scene.render.image_settings.color_mode = 'RGBA'

# Hide lineart layer
lineartCollection = None
def traverse_tree(t):
    yield t
    for child in t.children:
        yield from traverse_tree(child)

coll = bpy.context.scene.collection

# Find collection layer
valLayerCollection = None
view_layer = bpy.context.view_layer
layer_collections = [view_layer.layer_collection]
while layer_collections:
    layer_collection = layer_collections.pop(0)
    if layer_collection.collection.name == geometryCollectionName:
        valLayerCollection = layer_collection        
    layer_collections.extend(layer_collection.children)
    
if not valLayerCollection: throw ("layer collection for geometry was not found")

# Find other collections
lineArtCollection = None
geometryCollection = None
for c in traverse_tree(coll):
    if c.name == lineArtCollectionName:
        lineArtCollection = c
    elif c.name == geometryCollectionName:
        geometryCollection = c
        
if not lineArtCollection: throw ("lineart collection was not found with the name provided")
if not geometryCollection: throw ("geometry collection was not found with the name provided")

# Cache
prevLineArtCollectionHide = lineArtCollection.hide_render
prevGeometryCollectionHide = geometryCollection.hide_render
prevValLayerCollectionHoldout = valLayerCollection.holdout

# Render values
lineArtCollection.hide_render = True
geometryCollection.hide_render = False
valLayerCollection.holdout = False

bpy.ops.render.render(write_still=True)

# Render lineart
bpy.context.scene.render.engine = "BLENDER_EEVEE_NEXT"
lineArtCollection.hide_render = False
geometryCollection.hide_render = False
valLayerCollection.holdout = True

bpy.context.scene.render.filepath = fileFolderPath + "/" + fileName + "_lines.png"
bpy.ops.render.render(write_still=True)

# Reset previous settings
bpy.context.scene.render.engine = prevRenderEngine
bpy.context.scene.render.filepath = prevFilePath
bpy.context.scene.render.film_transparent = prevFilmTransparent
bpy.context.scene.render.image_settings.file_format = prevFileFormat
bpy.context.scene.render.image_settings.color_mode = prevColorMode

lineArtCollection.hide_render = prevLineArtCollectionHide
geometryCollection.hide_render = prevGeometryCollectionHide
valLayerCollection.holdout = prevValLayerCollectionHoldout
