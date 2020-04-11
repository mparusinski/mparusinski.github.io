Pixel Pal (PART 3) : Measuring performance
#################################################
:date: 2020-04-11 15:29
:author: Michal Parusinski
:category: Linux, HiDPI, PixelPal
:slug: pixel-pal-metrics
:status: published

Pixel Pal is a project I have started whose purpose is to bring new life to 
old icon themes. Many old icon themes are in raster format and are not
available for HiDPI screens (their resolution are too small). Currently the 
only way to handle old icon themes is to resample them by the desired factor,
but the icons look pixelated.

This is the third article about this project. Here are the other two:

1. `Part #1 Explaining the project <https://michal.parusinski.me/pixel-pal-adapting-old-icon-themes-for-hidpi-screens.html>`_.
2. `Part #2 Building the dataset <https://michal.parusinski.me/pixel-pal-gathering-data.html>`_

In this part I will be talking about metrics. Before going on about training
deep learning networks to up sample intelligently icon images, we need
ways to measure if our models are doing a good job. Especially we need
to know if a model does better than simply pixel doubling.

+----------------------------------------------------------------+----------------------------------------------------------------+
| 32x32 pixels version of the icon up sampled (pixel doubling)   | 64x64 pixels version of the icon                               |
+================================================================+================================================================+
| .. figure:: {filename}/images/pixelpal-example1-icon-32x32.png | .. figure:: {filename}/images/pixelpal-example1-icon-64x64.png |
|    :scale: 50%                                                 |    :scale: 50%                                                 |
|    :alt: 32 by 32 pixels version of the icon                   |    :alt: 64 by 64 pixels version of the icon                   |
+----------------------------------------------------------------+----------------------------------------------------------------+

The images above show side by side the same vector icon but the left icon was rasterized as a 32 by 32 pixels image and
the right icon was rasterized as a 64 by 64 pixels. Furthermore the 32 by 32 pixels was up sampled (simple pixel doubling)

As you can see the two images are similar but not identical. We need some way to measure how similar the two are.
Simple counting the number of identical pixels is problematic. Because two pixels aren't identical does not mean they are
not similar. Counting the number of identical pixels as a metric will probably be too critical. So for this project
I will rely on two metrics suggested in the following article : `An Introduction to Super Resolution using Deep Learning <https://medium.com/beyondminds/an-introduction-to-super-resolution-using-deep-learning-f60aff9a499d>`_.
The metrics in question are the following :

1. `Peak Signal to Noise Ratio (PSNR) <https://en.wikipedia.org/wiki/Peak_signal-to-noise_ratio>`_
2. `Structural Similarity (SSIM) <https://en.wikipedia.org/wiki/Structural_similarity>`_

For information the metrics for the pair of images above are :

1. Peak Signal to Noise Ratio: 16.913143157958984
2. Structural Similarity     : 0.8310688138008118

So we should to better than that.
