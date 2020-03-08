Pixel Pal (PART 2) : Gathering data for Pixel Pal
#################################################
:date: 2020-02-15 10:24
:author: Michal Parusinski
:category: Linux, HiDPI, PixelPal
:slug: pixel-pal-gathering-data
:status: draft

Pixel Pal is a project I have started whose purpose is to bring new life to 
old icon themes. Many old icon themes are in raster format and are not
available for HiDPI screens (their resolution are too small). Currently the 
only way to handle old icon themes is to resample them by the desired factor,
but the icons look pixelated.

To solve this I will use artificial intelligence and more precisely deep
learning. The idea is to teach a neural network how to upsample icons in a 
manner that takes into account the shape of the underlying icon. In other
words the idea is to do better than increasing the number of pixels. However
to teach a neural network you need lots of data. In our case the data is a
collection of icons for which we have both low resolution and HiDPI resolution
versions.

Thankfully due to open source a lot of icons themes are available for which we
have both. There are some requirements:

1. The icon theme's licence needs to allow use theme to make a derivative
   product. To be safe I will stick to open source licences.
2. There needs to be enough data to teach a network. However I will
   intentionally not get too much data to explore data augmentation techniques.
3. We need to anticipate the split between testing and training data. Testing
   data is only used once we fully trained and optimised the best neural
   network architecture. It tells us how well the model is performing. In order
   to have a good metric, I believe I should have at least two icon themes for
   testing. 
4. A good split between testing and training data is 20 percent testing data,
   and 80 percent training data. If I have two icon themes for testing, I
   should eight icon themes for training.

I have downloaded 10 different icons themes all containing
svg formatted icons. Eight of the icon themes will be used 
for training and the remaining two will be used for 
evaluating the real world performance of the model (testing
data set).

Finally I have chosen two really old icon themes for which 
no svg formats are available. The idea here is to judge 
whether the project has been a success. Because no svg
files are available an official metric can't be calculated,
which is why we need a testing data set with svg icons. 
Using old icons with no svg file format will showcase
whether using deep learning is actually useful for reviving
old icon sets. The old icon themes are the official 
`CDE <https://en.wikipedia.org/wiki/Common_Desktop_Environment>`_ 
icon theme and the icon theme from `OS/2 <https://en.wikipedia.org/wiki/OS/2>`_.
