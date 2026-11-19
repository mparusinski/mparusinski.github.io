Pixel Pal (PART 1) : Adapting old icon themes for HiDPI screens
###############################################################
:date: 2020-01-27 18:46
:modified: 2026-11-08 15:22
:author: Michal Parusinski
:category: Linux, HiDPI, PixelPal
:slug: pixel-pal-adapting-old-icon-themes-for-hidpi-screens
:status: published

I am starting a new open source project. The goal is to improve HiDPI support by upscaling icon themes with AI: old software relies on icon themes in raster format. These are not suitable for HiDPI screens. Low-resolution icons (e.g. 32×32) do not render well on HiDPI screens. The solution is to simply do pixel doubling, but this results in an ugly pixelated look.

.. figure:: {filename}/images/pixel-pal-part1-upscaled-icon.png
   :alt: Upscaled image of a file icon illustrating pixelated look

My new project will do better by upscaling icon themes with AI. Specifically by using super-resolution deep learning `models <https://arxiv.org/pdf/1808.03344.pdf>`_. These neural networks rely on subtle statistical relations between the pixels of an image. For instance, corner pixels of an object have similar colour. Another example is that icons frequently feature lines and curves.

A series of blog posts will detail the project’s progress. The next post `here <{filename}/project-pixel-pal-data.rst>`_ covers gathering data.
