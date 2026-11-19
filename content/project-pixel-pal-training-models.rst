Pixel Pal (PART 4) : Training a model
#####################################
:date: 2020-04-19 14:41
:modified: 2026-11-08 15:23
:author: Michal Parusinski
:category: Linux, HiDPI, PixelPal
:slug: pixel-pal-training
:status: published

This article is part of a series about upscaling icon themes with AI. While this page is part 4, `part 3 is available here <{filename}/project-pixel-pal-metrics.rst>`_ and `part 5 is available here <{filename}/project-pixel-pal-data-augmentation.rst>`_.

Pixel Pal is a project I have started whose purpose is to bring new life to old icon themes. Many old icon themes are in raster format and are not available for HiDPI screens (their resolution are too small). Currently the only way to handle old icon themes is to turn one pixels into four or nine. But it  looks pixelated. The goal of this project is to use deep learning to upsample small icons into icons for HiDPI screens.

In this part I will be training models. To build and train models I will use _Tensorflow: https://www.tensorflow.org/ and _Keras: https://keras.io/. Tensorflow and keras are at this point the industry standard for neural networks in Python. I won’t explain how to train networks in Keras. This is already widely covered. In this section I want to talk about a couple of important things to do when training to avoid wasting time (training well is time consuming):

#. Output metrics during learning not just the loss to visualise the learning live.
#. Use a validation dataset to measure the progress of learning on a dataset which is different from the training dataset. The point is to see the real progress of the learning and spot early issues like overfitting (or learning too fast).
#. Use a early stopping callback : This will check the progress of the validation metrics and stop the learning if the training algorithm is no longer learning. This helps avoid of leaving the training algorithm going on for nothing.
#. Use checkpoints : This will save the model regularly and if your training crashes you can restart from where you left.
#. Regularly save the output (as an image) of the neural network on fixed image inputs. This helps you visualise the progress of the learning.
