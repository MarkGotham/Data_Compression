## Background

JPEG reads values from a matrix in a 'zigzag'
from the 'DC coefficient' (0,0) and continuing as shown below.

$$
\begin{pmatrix}
\rightarrow & \swarrow & \rightarrow & \swarrow & \rightarrow & \swarrow & \rightarrow & \swarrow\\
\downarrow & \nearrow & \swarrow & \nearrow & \swarrow & \nearrow & \swarrow & \downarrow\\
\nearrow & \swarrow &\nearrow & \swarrow & \nearrow & \swarrow & \nearrow & \swarrow\\
\downarrow & \nearrow & \swarrow & \nearrow & \swarrow & \nearrow & \swarrow & \downarrow\\
\nearrow & \swarrow & \nearrow & \swarrow & \nearrow & \swarrow & \nearrow & \swarrow\\
\downarrow & \nearrow & \swarrow & \nearrow & \swarrow & \nearrow & \swarrow & \downarrow\\
\nearrow & \swarrow & \nearrow & \swarrow & \nearrow & \swarrow & \nearrow & \swarrow\\
\rightarrow & \nearrow & \rightarrow & \nearrow & \rightarrow & \nearrow & \rightarrow & .\\
\end{pmatrix}
$$


The scan changes only the order.
Grouping zeros towards the end can help
run-length coding store a long sequence of zeros in a short description.

For example, `[[1, 2, 3], [4, 5, 6]]` becomes `[1, 2, 4, 5, 3, 6]`.
Use the original shape to reverse the scan and check every entry.

## Task

- Type: Implement
- Task: Implement the zigzag scan to
  - Map from an $M$ x $N$ matrix into a 'flat' list (or $1$ x $MN$ matrix).
  - Check that scanning the same matrix twice produces identical results.
  - Bonus: Write the inverse function mapping from $1$ x $MN$ to $M$ x $N$. 
- Reference implementation: `zigzag.transform` (the same function handles both directions).
