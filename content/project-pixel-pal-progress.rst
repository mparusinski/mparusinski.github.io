Pixel Pal (PART 6) : Early progress reports
#################################################
:date: 2021-05-07 23:59
:author: Michal Parusinski
:category: Linux, HiDPI, PixelPal
:slug: pixel-pal-progress
:status: published

Pixel Pal is a project I have started whose purpose is to bring new life to 
old icon themes. Many old icon themes are in raster format and are not
available for HiDPI screens (their resolution are too small). Currently the 
only way to handle old icon themes is to resample them by the desired factor,
but the icons look pixelated.

Here is a link to a `PDF <{filename}/pdfs/report_progress_20200507.pdf>`_ showing progress in the project.
The PDF showcases various models performing data augmentation. The results are still blurry

+-----------------------------------------------------------------+---------------------------------------------------------------------+----------------------------------------------------------------+
| 32 x 32 pixel version of the icon                               | 32x32 augmented with one of the models                              | 64x64 pixels version of the icon                               |
+=================================================================+=====================================================================+================================================================+
| .. figure:: {filename}/images/pixelpal-example1-icon-32x32.png  | .. figure:: {filename}/images/pixelpal-example1-icon-augmented.png  | .. figure:: {filename}/images/pixelpal-example1-icon-64x64.png |
|    :scale: 33%                                                  |    :scale: 33%                                                      |    :scale: 33%                                                 |
|    :alt: 32 by 32 pixels version of the icon                    |    :alt: 32 by 32 pixel augmented with neural network               |    :alt: 64 by 64 pixels version of the icon                   |
+-----------------------------------------------------------------+---------------------------------------------------------------------+----------------------------------------------------------------+
