Pixel Pal (PART 6) : Early progress reports
###########################################
:date: 2021-05-07 23:59
:modified: 2026-11-08 16:19
:author: Michal Parusinski
:category: Linux, HiDPI, PixelPal
:slug: pixel-pal-progress
:status: published

This article is part of a series about upscaling icon themes with AI. While this page is part 6, `part 5 is available here <{filename}/project-pixel-pal-data-augmentation.rst>`_.

Pixel Pal is a project I have started to bring new life to old icon themes. Many old icon themes are in raster format and are not suited to HiDPI screens. Currently, the only way to handle old icon themes is to turn one pixel into four or nine, but the result looks pixelated. The goal of this project is to use deep learning to upsample small icons into icons for HiDPI screens.

There is some progress as this example shows.

.. raw:: html

   <table><tbody><tr><td><strong>Source 32 by 32 pixel version</strong></td><td><strong>Target 64 by 64 pixel (ideal) version</strong></td><td><strong>Neural network augmented output</strong></td></tr><tr><td><img src="/images/pixelpal-example1-icon-32x32.png" alt="Original 32 by 32 pixel icon showing a non empty folder which served as input to the neural network." width="150" height="113"/></td><td><img src="/images/pixelpal-example1-icon-64x64.png" alt="Original 64 by 64 pixel icon showing a non empty folder which served as target to the neural network." width="150" height="113"/></td><td><img src="/images/pixelpal-example1-icon-augmented.png" alt="Upscaled 64 by 364 pixel icon showing a non empty folder which can produced by the neural network." width="150" height="113"/></td></tr></tbody></table>

More examples can be found in the below PDF.

`report_progress_20200507 <{filename}/pdfs/report_progress_20200507.pdf>`_

`Download <{filename}/pdfs/report_progress_20200507.pdf>`_
