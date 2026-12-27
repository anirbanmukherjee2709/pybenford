---
myst:
  html_meta:
    description: "pybenford API reference: BenfordAnalysis, result classes, warnings, plot functions and lower-level utilities, generated from the docstrings."
---

# API reference

Generated from the docstrings of the installed package.

## Analysis

```{eval-rst}
.. autoclass:: pybenford.BenfordAnalysis
   :members:
```

## Results

```{eval-rst}
.. autoclass:: pybenford.TestResult
   :no-members:

.. autoclass:: pybenford.SummationResult
   :no-members:

.. autoclass:: pybenford.ChanceFitResult
   :no-members:

.. autoclass:: pybenford.statistics.DistortionResult
   :no-members:

.. autoclass:: pybenford.statistics.MantissaArcResult
   :no-members:

.. autoclass:: pybenford.statistics.SSDResult
   :no-members:

.. autoclass:: pybenford.statistics.SSDBand
   :no-members:

.. autoclass:: pybenford.DuplicationResult
   :no-members:

.. autoclass:: pybenford.DrillDownResult
   :no-members:

.. autoclass:: pybenford.MagnitudeResult
   :no-members:

.. autoclass:: pybenford.DevelopmentResult
   :no-members:

.. autoclass:: pybenford.DataProfile
   :no-members:

.. autoclass:: pybenford.Stratum
   :no-members:

.. autoclass:: pybenford.CleaningReport
   :no-members:
```

## Warnings

```{eval-rst}
.. autoclass:: pybenford.SmallSampleWarning

.. autoclass:: pybenford.LowExpectedCountWarning

.. autoclass:: pybenford.MADSampleSizeWarning
```

## Plots

Requires the `plot` extra. Also importable from the top-level `pybenford` namespace.

```{eval-rst}
.. autofunction:: pybenford.visualization.plot_digit_test
.. autofunction:: pybenford.visualization.plot_z_scores
.. autofunction:: pybenford.visualization.plot_summation
.. autofunction:: pybenford.visualization.plot_distortion_factor
.. autofunction:: pybenford.visualization.plot_mantissa_arc
.. autofunction:: pybenford.visualization.plot_ordered_mantissas
```

## Lower-level utilities

```{eval-rst}
.. autofunction:: pybenford.to_numeric_array
.. autofunction:: pybenford.clean_numeric_array
.. autofunction:: pybenford.data_profile
.. autofunction:: pybenford.digit_counts
.. autofunction:: pybenford.second_order_differences
.. autofunction:: pybenford.summation_by_digits
.. autofunction:: pybenford.number_duplication
.. autofunction:: pybenford.statistics.ssd_test
.. autofunction:: pybenford.statistics.mad_null_mean

.. autoclass:: pybenford.DigitFrequencies
   :no-members:

.. autoclass:: pybenford.SummationFrequencies
   :no-members:
```
