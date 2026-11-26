Title: A Kennel in Blender
Date: 2026-10-02 17:05
Modified: 2026-11-10 15:01
Category: 3D
Tags: 3D, art, blender, technology
Slug: a-kennel-in-blender
Authors: Michal Parusinski
Summary: A detailed record of my work learning Blender and building a virtual textured Kennel
Status: published

About a year ago I started experimenting with all kinds of graphical stuff. From simply learning how to draw with pencils of varying hardness, to figuring out how to use digital tools like Krita or Inkscape. Recently I decided to give Blender a three-dimensional try.

## Project

I find that the best way to learn a tool is to try a simple project. For me, in honour of my Shetland sheepdog, I chose to create a virtual kennel. In my opinion it is the perfect beginner’s task. It is more complex than a cube/cylinder variant but the geometry stays straightforward. Not every face is parallel; there are multiple objects and extrusions to be done, …

## Creating the objects

The first step was to turn the starting cube into a house-shaped object using basic editing tools including the loop cut tool.

<figure>
  <video controls style="width: 100%; height: auto;" aria-label="Blender object showing a bulky house-like construct" src="/images/kennel-1-object.webm">
    Your browser does not support the video tag — <a href="/images/kennel-1-object.webm">download the clip</a>.
  </video>
  <figcaption>Blender object showing a bulky house-like construct</figcaption>
</figure>

So far it is just a big bulky block; the desired kennel needs an opening. To create an opening, I created additional objects (one cylinder and one elongated cube) which I then used to extrude the original object using a boolean modifier. Basically I cut a hole. Finally I added a second object to be the roof, which I placed on the first object using snapping.

<figure>
  <video controls style="width: 100%; height: auto;" aria-label="Blender object showing a bulky house-like construct with an extruded hole" src="/images/kennel-4-roof.webm">
    Your browser does not support the video tag — <a href="/images/kennel-4-roof.webm">download the clip</a>.
  </video>
  <figcaption>Blender object showing a bulky house-like construct with an extruded hole</figcaption>
</figure>

## Adding textures

The next step is to add textures to the two objects. I chose to make the base wooden and use red roof tiles for the roof. I downloaded the assets from [https://ambientcg.com/](https://ambientcg.com/).

Applying textures is quite straightforward. It is mostly dragging and dropping texture files into Blender and connecting the different boxes appropriately. It is almost as simple as putting the red wire into the red socket, blue wire into the blue socket, once you understand the purpose of various files.

Applying a texture is not just mapping an image to a 3D structure. There are other files like normal mapping which will fake bumps and dents in the lighting without adding details to the object.

![View of Blender's texture mapping](images/kennel-3-texture.webp)

Texture mapping doesn’t always work on the first try. The roof, for instance, was stretched.

### Fixing textures through UV unwrapping

The roof looks just wrong. That is because when mapping the texture to the roof, the right side has a large chunk of the image but the left gets a small chunk which ends up being stretched.

<figure>
  <video controls style="width: 100%; height: auto;" aria-label="Blender object showing a bulky house-like construct with an extruded hole, and stretched texture applied" src="/images/kennel-5-texture-problem.webm">
    Your browser does not support the video tag — <a href="/images/kennel-5-texture-problem.webm">download the clip</a>.
  </video>
  <figcaption>Blender object showing a bulky house-like construct with an extruded hole, and stretched texture applied</figcaption>
</figure>

The reason for that is how texture is mapped onto the object. This process is called UV unwrapping. To fix the unwrapping, I identified the face that was squashed and stretched it out.

<figure>
  <video controls style="width: 100%; height: auto;" aria-label="Highlighting the UV unwrapping process for texture" src="/images/kennel-6-fixing-uv-unwrapping.webm">
    Your browser does not support the video tag — <a href="/images/kennel-6-fixing-uv-unwrapping.webm">download the clip</a>.
  </video>
  <figcaption>Highlighting the UV unwrapping process for texture</figcaption>
</figure>

Finally, this fixes the unwrapping and how the texture looks.

<figure>
  <video controls style="width: 100%; height: auto;" aria-label="Blender object showing a bulky house-like construct with an extruded hole, and texture applied well" src="/images/kennel-7-uv-unwrapped.webm">
    Your browser does not support the video tag — <a href="/images/kennel-7-uv-unwrapped.webm">download the clip</a>.
  </video>
  <figcaption>Blender object showing a bulky house-like construct with an extruded hole, and texture applied well</figcaption>
</figure>

## Publishing to the web

To export my asset, I decided to create a GLB file to then incorporate it into a web-friendly tool. The challenge here is to avoid huge web-unfriendly files. To achieve this, I used compression (in my case Draco compression) and updated my textures to 1K formats instead of 4K. On more complex models, there is more to do (see [https://docs.blender.org/manual/en/latest/addons/scene\_gltf2.html](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html)). Here is the result:

<script type="module" src="https://cdn.jsdelivr.net/npm/@google/model-viewer@3.5.0/dist/model-viewer.min.js"></script>

<model-viewer src="/images/kennel2-web.glb" alt="Web 3D viewer for Blender kennel model" camera-controls auto-rotate style="width: 100%; height: 350px;"></model-viewer>
