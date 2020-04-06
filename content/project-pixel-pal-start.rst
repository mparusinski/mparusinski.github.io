Pixel Pal (PART 1) : Adapting old icon themes for HiDPI screens
###############################################################
:date: 2020-01-27 18:46
:author: Michal Parusinski
:category: Linux, HiDPI, PixelPal
:slug: pixel-pal-adapting-old-icon-themes-for-hidpi-screens
:status: published

I am starting a new open source project. The goal of this project
is to solve a recurring issue with HiDPI support. The issues is that 
many old software rely on icon themes in raster format which are not suitable for HiDPI
screens. To be more specific various software projects rely on icons which are
only in raster formats (e.g. JPG, PNG, ...) but not in vector format (e.g. SVG)
and are only available in low resolutions formats (e.g. 32x32) which is fine 
for non HiDPI screens but there is no equivalent for high resolution formats
required by HiDPI (e.g. 64x64). The naive solution is to simply is to do 
pixel doubling, but this results in an ugly pixelated look. My new project
will use some tools from artificial intelligence to do better.

The way to solve this issue using artificial intelligence is to use super
resolution deep learning `models <https://arxiv.org/pdf/1808.03344.pdf>`_.
These deep learning neural networks rely on images not being random but
representations of real things where there are subtle statistical relations
between the pixels of an image in practice. A simple example of how pixels
can be related to one another is that often there are lines and curves in
images.

A series of blog posts will detail the progress of the project.
