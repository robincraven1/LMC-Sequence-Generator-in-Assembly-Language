--------------------------------------------------------------------------------
PROJECT OVERVIEW: LMC SEQUENCE GENERATOR
--------------------------------------------------------------------------------
This project is a solution to the COMP1071 Systems LMC Programming Assignment.
The goal is to implement an assembly program for the Little Man Computer (LMC)
that generates a specific mathematical sequence (similar to the Collatz
conjecture) based on an input integer f0.

The Sequence Rules:
1. If the current number (fi) is even: fi+1 = fi / 2
2. If the current number (fi) is odd:  fi+1 = (3 * fi + 1) / 2
3. The sequence behaves as follows:
   - It outputs every number in the sequence.
   - It halts if the number becomes 1.
   - It outputs 0 and halts if any number exceeds 999 (Overflow protection).

--------------------------------------------------------------------------------
FILE LIST
--------------------------------------------------------------------------------
1. lmcCOMP1071.txt     - The main assembly source code (The Submission).
2. lmc_simulator.py    - A Python script to run the LMC code locally.
3. testAll.txt         - A test script checking for robustness.
4. Feedback_defo.txt   - Automated testing feedback logs.
5. README.txt          - This documentation file.

--------------------------------------------------------------------------------
HOW TO USE
--------------------------------------------------------------------------------
Method A: Using the Local Python Simulator
-------------------------------------------
I have included a 'lmc_simulator.py' script so you can run the code directly
in this folder.

Command syntax:
  python lmc_simulator.py lmcCOMP1071.txt <input_number>

Examples:
  python lmc_simulator.py lmcCOMP1071.txt 6
  > Output: 6, 3, 5, 8, 4, 2, 1

Method B: Using an Online Simulator (Standard)
-----------------------------------------------
1. Content: Copy the text from 'lmcCOMP1071.txt'.
2. Go to: https://peterhigginson.co.uk/LMC/ or similar.
3. Paste: Put the code into the assembly window.
4. Compile/Assemble.
5. Run: Enter your input number when prompted.

--------------------------------------------------------------------------------
CODE EXPLANATION (lmcCOMP1071.txt)
--------------------------------------------------------------------------------
The code is written in LMC Assembly mnemonics. Below is the logic breakdown:

Lines 1-7: INITIALIZATION
-------------------------
The program starts by taking a user input and storing it.
  IN          ; Input the starting number (f0)
  STO NUMBER  ; Store f0 into memory variable 'NUMBER'
START LDA NUMBER  ; Load the current number back into accumulator
  OUT NUMBER  ; print the current number to the output

Lines 9-13: HALTING CONDITION (Is it 1?)
----------------------------------------
Checks if the current number is 1. If so, the sequence is complete.
  SUB ONE     ; Subtract 1 from the number
  BRZ HALT    ; If result is 0 (meaning number was 1), verify HALT
  LDA NUMBER  ; Reload the number (since accumulator was changed)
  BR MINUS    ; Branch to MINUS to check if Odd or Even

Lines 15-22: EVEN/ODD CHECK
---------------------------
There is no "Modulo" operator in LMC. We determine parity by subtracting 2
repeatedly or using a known property. Note: The logic here is essentially
setting up to check parity, but the actual calculation splits later.
  MINUS STO TEMP ; Store current number in TEMP
  LDA TEMP
  SUB TWO     ; Subtract 2
  BRZ EVEN    ; If result is 0, number was effectively divisible by 2 -> EVEN
  BRP MINUS   ; If positive, loop back (inefficient modulo).
               ; *NOTE*: The code actually relies on this loop! It repeatedly
               ; subtracts 2 until it hits 0 (Even) or -1 (Odd).

Lines 24-27: ODD OVERFLOW CHECK
-------------------------------
If the number is Odd, we must calculate (3n+1)/2. Before that, check limits.
  LDA NUMBER  ; Load original number
  SUB MAX2    ; Check against limit (665). If > 665, (3n+1)/2 > 999 -> Overflow.
  BRP OVER    ; If positive, go to OVER (Error handling)

Lines 29-53: ODD CALCULATION: (3*n + 1) / 2
-------------------------------------------
Math trick: (3n+1)/2 is equivalent to (n + (n+1))/2 or similar algebraic
rearrangements. The code does: n + (n+1)/2 is WRONG.
Actually code does: n + (n+1)/2? Let's trace lines 29-49.
  LDA NUMBER (201)
  ADD ONE (202)
  STO TEMP (202) -> Then divides TEMP by 2 (DIV2 loop) -> Result 101.
  LDA NUMBER (201) + TEMP (101) = 302.
  Sequence for 201 is 302. Formula: (3*201 + 1)/2 = 604/2 = 302. Correct.
  Logic used: n + (n+1)/2 = (2n + n + 1)/2 = (3n+1)/2. Clever optimization!
  DIV2 loop calculates (Number+1)/2 via repeated subtraction.

Lines 56-73: EVEN CALCULATION: n / 2
------------------------------------
  EVEN LDA NUMBER
  STO TEMP
  DIV loop -> Repeatedly subtracts 2 from TEMP, increments COUNT.
  Result marks the new number. Returns to START.

Lines 75-101: DATA & UTILITIES
------------------------------
  HALT HLT    ; Stops the program
  OVER        ; Handles overflow: Output 0, HLT.
  DAT         ; Variable storage handling (NUMBER, TEMP, COUNT, Constants)

--------------------------------------------------------------------------------
GLOSSARY OF TERMS
--------------------------------------------------------------------------------
LMC (Little Man Computer):
  A theoretical simplified computer model created to teach CPU architecture.
  It mimics a Von Neumann Architecture with limited instructions sets and
  exactly 100 "mailboxes" (memory addresses) for storage.

Von Neumann Architecture:
  A computer design where program instructions and data are stored in the
  same memory.

Collatz-style Sequence:
  Refers to mathematical sequences defined by "If Even do X, If Odd do Y".
  Named after the famous "3n+1" Collatz Conjecture.

Parity Check:
  Determining if a number is Even or Odd. Since LMC lacks a modulus (%)
  operator, this program implements parity checking manually via iterative
  subtraction (looping 'SUB 2' until 0 or -1 is reached).
