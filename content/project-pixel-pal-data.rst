Pixel Pal (PART 2) : Gathering data for Pixel Pal
#################################################
:date: 2020-02-15 10:24
:modified: 2026-11-08 15:22
:author: Michal Parusinski
:category: Linux, HiDPI, PixelPal
:slug: pixel-pal-gathering-data
:status: published

This article is part of a series about upscaling icon themes with AI. While this page is part 2, `part 1 is available here <{filename}/project-pixel-pal-start.rst>`_ and `part 3 is available here <{filename}/project-pixel-pal-metrics.rst>`_.

Pixel Pal is a project I have started whose purpose is to bring new life to old icon themes. Many old icon themes are in raster format and are not available for HiDPI screens because the icons are low-resolution. Currently the only way to handle old icon themes is to resample them by the desired factor, but the icons look pixelated. The goal of this project is to upscale icon themes with AI.

To solve this, I will use artificial intelligence and more precisely, deep learning. The idea is to train a neural network how to upsample icons in a manner that takes into account the shape of the underlying icon. In other words the idea is to do better than increasing the number of pixels. However, to train a neural network you need lots of data. In our case the data is a collection of icons for which we have both low resolution and HiDPI resolution versions.

Thankfully, a lot of icon themes are available for which we have both. There are some requirements:

#. The icon theme’s license needs to allow making derivatives. To be safe, I will stick to open source licenses.
#. There needs to be enough data to train a network. However, I will intentionally not get too much data to explore data augmentation techniques.
#. We need to have the ability to split data well in various sets: training, validation, test and real-world data.

Let me explain the splitting of the data a little more by using an analogy. Training a network is a bit like taking a course at university. You get a lot of material through the course and at the end of the course there is a final exam. You are not allowed to see the final exam.

The course material is your real training data, and the final exam is test data. The point of test data is to evaluate the real performance of the network. But the test data is not part of the course. For the test data I have another real-world data set which is there for me to use the network for the first time on a real task; in other words, non-course material. The real-world data will correspond to some old icon themes (OS/2, CDE).

Furthermore, real training data will be split. To use our analogy to learn the course and pass the final exam with a good grade you do practice tests. This is done by splitting our real training data into a smaller training data set and a validation data set.

So, to recap, we have :

#. Training data : Use for training the network
#. Validation data : Use for evaluating the training
#. Test data : Use for evaluating the performance of the network
#. Real-world data : To test the use of the software on an actual use case.

Let me explain a bit more about the use of real-world data. I have chosen two very old icon themes for which no SVG formats are available. This data set allows me to judge whether the project has been a success qualitatively.

Because no SVG files are available an official metric can’t be calculated, which is why we need test data with SVG icons. Using old icons with no SVG file format will show whether using deep learning is actually useful for reviving old icon themes. The old icon themes are the official `CDE <https://en.wikipedia.org/wiki/Common_Desktop_Environment>`_ icon theme and the icon theme from `OS/2 <https://en.wikipedia.org/wiki/OS/2>`_.
