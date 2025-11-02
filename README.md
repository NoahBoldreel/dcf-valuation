# Discounted Cash Flow (DCF) Valuation Model.

A **DCF valuation model** written in Python by **Noah Boldreel**, BSc Economics & Business Administration student at **Aarhus BSS, Aarhus University**.  
 
The project aims to demonstrate how valuation theory can be implemented in Python to calculate **EV** and **IV/share** using **FCF**, the **WACC**, and the **terminal growth rate (g)**.  

---

## Overview  
The model provides an implementation of one of the most widely used valuation models in finance.  
This was my first independent project after starting my education at Aarhus University and was built to combine financial theory with Python.  

Developed and maintained by **Noah Boldreel**.  

---

## Features  

- Calculates **EV** using the Gordon Growth model.  
- Derives **EqV** and **EqV/share**.  
- Provides **sensitivity analysis** for **WACC × g**.  
- Includes input validation for extra reliability.  
- Runs directly in the command line without the need for external dependencies.  
- Documented with simple explanations.  

---

## Formula Reference  

$begin:math:display$
EV = \\sum_{t=1}^{T} \\frac{FCF_t}{(1 + WACC)^t} + \\frac{FCF_{T+1}}{(WACC - g)(1 + WACC)^T}
$end:math:display$

Where:  
- $begin:math:text$FCF_t$end:math:text$: Free Cash Flow in year *t*  
- $begin:math:text$WACC$end:math:text$: Weighted Average Cost of Capital  
- $begin:math:text$g$end:math:text$: Terminal growth rate (must be less than WACC)  
- $begin:math:text$EV$end:math:text$: Enterprise Value  

---

## How to Run  

```bash
python3 dcf.py --demo --sens
```

### Custom input example
```bash
python3 dcf.py --fcfs 90,95,100,105,110 --wacc 0.1 --g 0.2 --net-debt 500 --shares 100
```

---

## Sample Output  

```
======================================================
            DCF VALUATION MODEL (FCFF + TV)
======================================================

PV of explicit FCFs : 396 DKK m
PV of terminal value: 1 273 DKK m
Enterprise Value    : 1 669 DKK m
Equity Value        : 1 169 DKK m
Value per share     : 11.69
```

---

## About the Author  

**Noah Boldreel**
BSc Economics & Business Administration, Aarhus BSS, Aarhus University  

Student at Aarhus University with a strong interest in corporate finance, financial analysis**, and consulting.  
Projects on my GitHub represent my learning process, building financial models primarily with Python.  
I aim to make analytical models that have real world use cases.

[GitHub Profile](https://github.com/NoahBoldreel)  
[LinkedIn](https://www.linkedin.com/in/noah-boldreel-29b8032b5/)  

---

## License  

This project and its documentation are © 2025 **Noah Boldreel**.  
Released under the **MIT License**, allowing free use, modification, and distribution with proper credit.  

If you reference, reuse, or adapt this work, please attribute:  
> *"DCF Valuation Model — created by Noah Boldreel (Aarhus BSS, Aarhus University)"*  