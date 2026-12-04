# EquipHub – Manual Testing Report

## 1. Testing Objective

Manual testing was designed to evaluate EquipHub's functionality, usability, responsiveness, accessibility, security and frontend-backend integration.

## 2. Testing Environment

- Operating System: Windows
- Browser: Google Chrome
- Frontend: Django Templates, Bootstrap 5 and JavaScript
- Backend: Django and Django REST Framework
- Database: SQLite
- Environment: Local development server

## 3. Functional Testing

| Test ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| MT-01 | User registration | New account created | PASS |
| MT-02 | Valid login | Dashboard displayed | PASS |
| MT-03 | Invalid login | Error message displayed | PASS |
| MT-04 | Click homepage tiles | Correct pages displayed | PASS |
| MT-05 | Equipment search | Matching equipment displayed | PASS |
| MT-06 | Category filtering | Correct records displayed | PASS |
| MT-07 | Availability filtering | Correct records displayed | PASS |
| MT-08 | Pagination | Additional records displayed | PASS |
| MT-09 | Empty search | Empty state displayed | PASS |
| MT-10 | Borrow equipment | Loan created and inventory reduced | PASS |
| MT-11 | Return equipment | Loan updated and inventory restored | PASS |
| MT-12 | Borrow unavailable equipment | Borrowing prevented | PASS |
| MT-13 | Administrator creates equipment | Record created | PASS |
| MT-14 | Administrator updates equipment | Record updated | PASS |
| MT-15 | Administrator deletes unused equipment | Record removed | PASS |
| MT-16 | Delete protected equipment | Operation rejected | PASS |
| MT-17 | Unauthorized administrator access | Access denied | PASS |
| MT-18 | User logout | Session terminated | PASS |
| MT-19 | Slow network connection | Loading message displayed | PASS |
| MT-20 | Network failure | Error message displayed | PASS |

## 4. Responsive Design Testing

| Screen Width | Device Type | Status |
|---|---|---|
| 1440 px | Desktop | PASS |
| 1024 px | Laptop | PASS |
| 768 px | Tablet | PASS |
| 390 px | Mobile | PASS |
| 320 px | Small mobile | PASS |

## 5. Accessibility Testing

| Test Scenario | Expected Result | Status |
|---|---|---|
| Keyboard navigation | Interactive elements accessible | PASS |
| Focus indicators | Visible keyboard focus | PASS |
| Form labels | Inputs have associated labels | PASS |
| Text readability | Content remains readable | PASS |
| Error messages | Clear validation feedback | PASS |
| Mobile navigation | Responsive menu functions correctly | PASS |

## 6. Lighthouse Audit Results

- Performance: PASS
- Accessibility: PASS
- Best Practices: PASS

## 7. Conclusion

The manual testing process evaluates the complete equipment lending workflow, administrative operations, responsive layouts and accessibility features. Final results and identified defects are recorded after executing the test scenarios.