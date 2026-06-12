# MIMIC-IV Dataset Column Summary

## Dataset Path: C:\Users\Shubham.Athare\OneDrive - R Systems International Ltd\Desktop\RS\mimic-iv-clinical-database-demo-2.2\dataset


## HOSP FILES

| File | Columns | Rows (approx) | Size (MB) |
|------|---------|---------------|-----------|
| admissions.csv | 16 | 275 | 0.05 |
| d_hcpcs.csv | 4 | 89200 | 3.18 |
| d_icd_diagnoses.csv | 3 | 109775 | 8.44 |
| d_icd_procedures.csv | 3 | 85257 | 7.0 |
| d_labitems.csv | 4 | 1622 | 0.06 |
| diagnoses_icd.csv | 5 | 4506 | 0.12 |
| drgcodes.csv | 7 | 454 | 0.03 |
| emar.csv | 12 | 35835 | 4.99 |
| emar_detail.csv | 33 | 72018 | 6.9 |
| hcpcsevents.csv | 6 | 61 | 0.0 |
| labevents.csv | 16 | 107727 | 11.7 |
| microbiologyevents.csv | 25 | 2899 | 0.62 |
| omr.csv | 5 | 2964 | 0.12 |
| patients.csv | 6 | 100 | 0.0 |
| pharmacy.csv | 27 | 15306 | 3.24 |
| poe.csv | 12 | 45154 | 4.24 |
| poe_detail.csv | 5 | 3795 | 0.23 |
| prescriptions.csv | 21 | 18087 | 2.98 |
| procedures_icd.csv | 6 | 722 | 0.03 |
| provider.csv | 1 | 40508 | 0.27 |
| services.csv | 5 | 319 | 0.01 |
| transfers.csv | 7 | 1190 | 0.1 |

## ICU FILES

| File | Columns | Rows (approx) | Size (MB) |
|------|---------|---------------|-----------|
| caregiver.csv | 1 | 15468 | 0.09 |
| chartevents.csv | 11 | 668862 | 61.7 |
| d_items.csv | 9 | 4014 | 0.35 |
| datetimeevents.csv | 10 | 15280 | 1.59 |
| icustays.csv | 8 | 140 | 0.02 |
| ingredientevents.csv | 17 | 25728 | 4.28 |
| inputevents.csv | 26 | 20404 | 5.1 |
| outputevents.csv | 9 | 9362 | 0.77 |
| procedureevents.csv | 22 | 1468 | 0.26 |

## DETAILED COLUMN INFORMATION


### admissions.csv

**Columns (16):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `admittime` (object)
- `dischtime` (object)
- `deathtime` (float64)
- `admission_type` (object)
- `admit_provider_id` (object)
- `admission_location` (object)
- `discharge_location` (object)
- `insurance` (object)
- `language` (object)
- `marital_status` (object)
- `race` (object)
- `edregtime` (object)
- `edouttime` (object)
- `hospital_expire_flag` (int64)

**Sample Data (first row):**

- subject_id: 10004235
- hadm_id: 24181354
- admittime: 2196-02-24 14:38:00
- dischtime: 2196-03-04 14:02:00
- deathtime: nan
- admission_type: URGENT
- admit_provider_id: P03YMR
- admission_location: TRANSFER FROM HOSPITAL
- discharge_location: SKILLED NURSING FACILITY
- insurance: Medicaid
- ... and 6 more columns

### d_hcpcs.csv

**Columns (4):**

- `code` (object)
- `category` (float64)
- `long_description` (object)
- `short_description` (object)

**Sample Data (first row):**

- code: TD   
- category: nan
- long_description: Rn
- short_description: Rn

### d_icd_diagnoses.csv

**Columns (3):**

- `icd_code` (int64)
- `icd_version` (int64)
- `long_title` (object)

**Sample Data (first row):**

- icd_code: 90
- icd_version: 9
- long_title: Infectious colitis, enteritis, and gastroenteritis

### d_icd_procedures.csv

**Columns (3):**

- `icd_code` (int64)
- `icd_version` (int64)
- `long_title` (object)

**Sample Data (first row):**

- icd_code: 39
- icd_version: 9
- long_title: Other computer assisted surgery

### d_labitems.csv

**Columns (4):**

- `itemid` (int64)
- `label` (object)
- `fluid` (object)
- `category` (object)

**Sample Data (first row):**

- itemid: 50808
- label: Free Calcium
- fluid: Blood
- category: Blood Gas

### diagnoses_icd.csv

**Columns (5):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `seq_num` (int64)
- `icd_code` (object)
- `icd_version` (int64)

**Sample Data (first row):**

- subject_id: 10035185
- hadm_id: 22580999
- seq_num: 3
- icd_code: 4139
- icd_version: 9

### drgcodes.csv

**Columns (7):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `drg_type` (object)
- `drg_code` (int64)
- `description` (object)
- `drg_severity` (float64)
- `drg_mortality` (float64)

**Sample Data (first row):**

- subject_id: 10004235
- hadm_id: 22187210
- drg_type: HCFA
- drg_code: 864
- description: FEVER
- drg_severity: nan
- drg_mortality: nan

### emar.csv

**Columns (12):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `emar_id` (object)
- `emar_seq` (int64)
- `poe_id` (object)
- `pharmacy_id` (float64)
- `enter_provider_id` (object)
- `charttime` (object)
- `medication` (object)
- `event_txt` (float64)
- `scheduletime` (object)
- `storetime` (object)

**Sample Data (first row):**

- subject_id: 10005909
- hadm_id: 20199380
- emar_id: 10005909-74
- emar_seq: 74
- poe_id: 10005909-97
- pharmacy_id: 96110427.0
- enter_provider_id: nan
- charttime: 2144-10-31 05:56:00
- medication: Magnesium Sulfate
- event_txt: nan
- ... and 2 more columns

### emar_detail.csv

**Columns (33):**

- `subject_id` (int64)
- `emar_id` (object)
- `emar_seq` (int64)
- `parent_field_ordinal` (float64)
- `administration_type` (float64)
- `pharmacy_id` (float64)
- `barcode_type` (float64)
- `reason_for_no_barcode` (float64)
- `complete_dose_not_given` (float64)
- `dose_due` (float64)
- `dose_due_unit` (float64)
- `dose_given` (object)
- `dose_given_unit` (object)
- `will_remainder_of_dose_be_given` (float64)
- `product_amount_given` (float64)
- `product_unit` (float64)
- `product_code` (float64)
- `product_description` (float64)
- `product_description_other` (float64)
- `prior_infusion_rate` (float64)
- `infusion_rate` (float64)
- `infusion_rate_adjustment` (float64)
- `infusion_rate_adjustment_amount` (float64)
- `infusion_rate_unit` (float64)
- `route` (float64)
- `infusion_complete` (float64)
- `completion_interval` (float64)
- `new_iv_bag_hung` (float64)
- `continued_infusion_in_other_location` (float64)
- `restart_interval` (float64)
- `side` (float64)
- `site` (float64)
- `non_formulary_visual_verification` (float64)

**Sample Data (first row):**

- subject_id: 10039708
- emar_id: 10039708-1750
- emar_seq: 1750
- parent_field_ordinal: 1.1
- administration_type: nan
- pharmacy_id: 80400800.0
- barcode_type: nan
- reason_for_no_barcode: nan
- complete_dose_not_given: nan
- dose_due: nan
- ... and 23 more columns

### hcpcsevents.csv

**Columns (6):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `chartdate` (object)
- `hcpcs_cd` (int64)
- `seq_num` (int64)
- `short_description` (object)

**Sample Data (first row):**

- subject_id: 10005348
- hadm_id: 29176490
- chartdate: 2129-05-22
- hcpcs_cd: 93454
- seq_num: 1
- short_description: Cardiovascular

### labevents.csv

**Columns (16):**

- `labevent_id` (int64)
- `subject_id` (int64)
- `hadm_id` (int64)
- `specimen_id` (int64)
- `itemid` (int64)
- `order_provider_id` (float64)
- `charttime` (object)
- `storetime` (object)
- `value` (float64)
- `valuenum` (float64)
- `valueuom` (object)
- `ref_range_lower` (float64)
- `ref_range_upper` (float64)
- `flag` (object)
- `priority` (object)
- `comments` (float64)

**Sample Data (first row):**

- labevent_id: 172061
- subject_id: 10014354
- hadm_id: 29600294
- specimen_id: 1808066
- itemid: 51277
- order_provider_id: nan
- charttime: 2148-08-16 00:00:00
- storetime: 2148-08-16 01:30:00
- value: 15.4
- valuenum: 15.4
- ... and 6 more columns

### microbiologyevents.csv

**Columns (25):**

- `microevent_id` (int64)
- `subject_id` (int64)
- `hadm_id` (int64)
- `micro_specimen_id` (int64)
- `order_provider_id` (float64)
- `chartdate` (object)
- `charttime` (object)
- `spec_itemid` (int64)
- `spec_type_desc` (object)
- `test_seq` (int64)
- `storedate` (object)
- `storetime` (object)
- `test_itemid` (int64)
- `test_name` (object)
- `org_itemid` (float64)
- `org_name` (float64)
- `isolate_num` (float64)
- `quantity` (float64)
- `ab_itemid` (float64)
- `ab_name` (float64)
- `dilution_text` (float64)
- `dilution_comparison` (float64)
- `dilution_value` (float64)
- `interpretation` (float64)
- `comments` (object)

**Sample Data (first row):**

- microevent_id: 36
- subject_id: 10000032
- hadm_id: 25742920
- micro_specimen_id: 7814634
- order_provider_id: nan
- chartdate: 2180-08-06 00:00:00
- charttime: 2180-08-06 20:35:00
- spec_itemid: 70070
- spec_type_desc: SWAB
- test_seq: 1
- ... and 15 more columns

### omr.csv

**Columns (5):**

- `subject_id` (int64)
- `chartdate` (object)
- `seq_num` (int64)
- `result_name` (object)
- `result_value` (int64)

**Sample Data (first row):**

- subject_id: 10011398
- chartdate: 2146-12-01
- seq_num: 1
- result_name: Height (Inches)
- result_value: 63

### patients.csv

**Columns (6):**

- `subject_id` (int64)
- `gender` (object)
- `anchor_age` (int64)
- `anchor_year` (int64)
- `anchor_year_group` (object)
- `dod` (object)

**Sample Data (first row):**

- subject_id: 10014729
- gender: F
- anchor_age: 21
- anchor_year: 2125
- anchor_year_group: 2011 - 2013
- dod: nan

### pharmacy.csv

**Columns (27):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `pharmacy_id` (int64)
- `poe_id` (float64)
- `starttime` (object)
- `stoptime` (float64)
- `medication` (object)
- `proc_type` (object)
- `status` (object)
- `entertime` (object)
- `verifiedtime` (float64)
- `route` (float64)
- `frequency` (float64)
- `disp_sched` (float64)
- `infusion_type` (float64)
- `sliding_scale` (float64)
- `lockout_interval` (float64)
- `basal_rate` (float64)
- `one_hr_max` (float64)
- `doses_per_24_hrs` (float64)
- `duration` (float64)
- `duration_interval` (float64)
- `expiration_value` (float64)
- `expiration_unit` (float64)
- `expirationdate` (float64)
- `dispensation` (float64)
- `fill_quantity` (float64)

**Sample Data (first row):**

- subject_id: 10027602
- hadm_id: 28166872
- pharmacy_id: 24340150
- poe_id: nan
- starttime: 2201-10-30 12:00:00
- stoptime: nan
- medication: Midazolam
- proc_type: Miscellaneous Charges
- status: Inactive (Due to a change order)
- entertime: 2201-10-30 12:32:11
- ... and 17 more columns

### poe.csv

**Columns (12):**

- `poe_id` (object)
- `poe_seq` (int64)
- `subject_id` (int64)
- `hadm_id` (int64)
- `ordertime` (object)
- `order_type` (object)
- `order_subtype` (object)
- `transaction_type` (object)
- `discontinue_of_poe_id` (float64)
- `discontinued_by_poe_id` (float64)
- `order_provider_id` (object)
- `order_status` (object)

**Sample Data (first row):**

- poe_id: 10002930-456
- poe_seq: 456
- subject_id: 10002930
- hadm_id: 20282368
- ordertime: 2201-03-23 19:14:33
- order_type: General Care
- order_subtype: Other
- transaction_type: New
- discontinue_of_poe_id: nan
- discontinued_by_poe_id: nan
- ... and 2 more columns

### poe_detail.csv

**Columns (5):**

- `poe_id` (object)
- `poe_seq` (int64)
- `subject_id` (int64)
- `field_name` (object)
- `field_value` (object)

**Sample Data (first row):**

- poe_id: 10011398-23
- poe_seq: 23
- subject_id: 10011398
- field_name: Admit to
- field_value: Surgery

### prescriptions.csv

**Columns (21):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `pharmacy_id` (int64)
- `poe_id` (float64)
- `poe_seq` (float64)
- `order_provider_id` (float64)
- `starttime` (object)
- `stoptime` (float64)
- `drug_type` (object)
- `drug` (object)
- `formulary_drug_cd` (object)
- `gsn` (float64)
- `ndc` (float64)
- `prod_strength` (float64)
- `form_rx` (float64)
- `dose_val_rx` (float64)
- `dose_unit_rx` (float64)
- `form_val_disp` (float64)
- `form_unit_disp` (float64)
- `doses_per_24_hrs` (float64)
- `route` (float64)

**Sample Data (first row):**

- subject_id: 10027602
- hadm_id: 28166872
- pharmacy_id: 27168639
- poe_id: nan
- poe_seq: nan
- order_provider_id: nan
- starttime: 2201-10-30 12:00:00
- stoptime: nan
- drug_type: MAIN
- drug: Fentanyl Citrate
- ... and 11 more columns

### procedures_icd.csv

**Columns (6):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `seq_num` (int64)
- `chartdate` (object)
- `icd_code` (int64)
- `icd_version` (int64)

**Sample Data (first row):**

- subject_id: 10011398
- hadm_id: 27505812
- seq_num: 3
- chartdate: 2146-12-15
- icd_code: 3961
- icd_version: 9

### provider.csv

**Columns (1):**

- `provider_id` (object)

**Sample Data (first row):**

- provider_id: P003F3

### services.csv

**Columns (5):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `transfertime` (object)
- `prev_service` (float64)
- `curr_service` (object)

**Sample Data (first row):**

- subject_id: 10001725
- hadm_id: 25563031
- transfertime: 2110-04-11 15:09:36
- prev_service: nan
- curr_service: GYN

### transfers.csv

**Columns (7):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `transfer_id` (int64)
- `eventtype` (object)
- `careunit` (float64)
- `intime` (object)
- `outtime` (float64)

**Sample Data (first row):**

- subject_id: 10009049
- hadm_id: 22995465
- transfer_id: 30030230
- eventtype: discharge
- careunit: nan
- intime: 2174-05-31 14:21:47
- outtime: nan

### caregiver.csv

**Columns (1):**

- `caregiver_id` (int64)

**Sample Data (first row):**

- caregiver_id: 444

### chartevents.csv

**Columns (11):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `stay_id` (int64)
- `caregiver_id` (int64)
- `charttime` (object)
- `storetime` (object)
- `itemid` (int64)
- `value` (object)
- `valuenum` (float64)
- `valueuom` (object)
- `warning` (int64)

**Sample Data (first row):**

- subject_id: 10005817
- hadm_id: 20626031
- stay_id: 32604416
- caregiver_id: 6770
- charttime: 2132-12-16 00:00:00
- storetime: 2132-12-15 23:45:00
- itemid: 225054
- value: On 
- valuenum: nan
- valueuom: nan
- ... and 1 more columns

### d_items.csv

**Columns (9):**

- `itemid` (int64)
- `label` (object)
- `abbreviation` (object)
- `linksto` (object)
- `category` (object)
- `unitname` (float64)
- `param_type` (object)
- `lownormalvalue` (float64)
- `highnormalvalue` (float64)

**Sample Data (first row):**

- itemid: 226228
- label: Gender
- abbreviation: Gender
- linksto: chartevents
- category: ADT
- unitname: nan
- param_type: Text
- lownormalvalue: nan
- highnormalvalue: nan

### datetimeevents.csv

**Columns (10):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `stay_id` (int64)
- `caregiver_id` (int64)
- `charttime` (object)
- `storetime` (object)
- `itemid` (int64)
- `value` (object)
- `valueuom` (object)
- `warning` (int64)

**Sample Data (first row):**

- subject_id: 10002428
- hadm_id: 23473524
- stay_id: 35479615
- caregiver_id: 29441
- charttime: 2156-05-15 10:50:00
- storetime: 2156-05-15 10:50:00
- itemid: 225343
- value: 2156-05-11 00:00:00
- valueuom: Date
- warning: 0

### icustays.csv

**Columns (8):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `stay_id` (int64)
- `first_careunit` (object)
- `last_careunit` (object)
- `intime` (object)
- `outtime` (object)
- `los` (float64)

**Sample Data (first row):**

- subject_id: 10018328
- hadm_id: 23786647
- stay_id: 31269608
- first_careunit: Neuro Stepdown
- last_careunit: Neuro Stepdown
- intime: 2154-04-24 23:03:44
- outtime: 2154-05-02 15:55:21
- los: 7.702511574074075

### ingredientevents.csv

**Columns (17):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `stay_id` (int64)
- `caregiver_id` (int64)
- `starttime` (object)
- `endtime` (object)
- `storetime` (object)
- `itemid` (int64)
- `amount` (float64)
- `amountuom` (object)
- `rate` (float64)
- `rateuom` (object)
- `orderid` (int64)
- `linkorderid` (int64)
- `statusdescription` (object)
- `originalamount` (int64)
- `originalrate` (int64)

**Sample Data (first row):**

- subject_id: 10005817
- hadm_id: 20626031
- stay_id: 32604416
- caregiver_id: 4793
- starttime: 2132-12-17 05:00:00
- endtime: 2132-12-17 06:00:00
- storetime: 2132-12-17 06:01:00
- itemid: 227074
- amount: 49.999998807907104
- amountuom: ml
- ... and 7 more columns

### inputevents.csv

**Columns (26):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `stay_id` (int64)
- `caregiver_id` (int64)
- `starttime` (object)
- `endtime` (object)
- `storetime` (object)
- `itemid` (int64)
- `amount` (int64)
- `amountuom` (object)
- `rate` (float64)
- `rateuom` (float64)
- `orderid` (int64)
- `linkorderid` (int64)
- `ordercategoryname` (object)
- `secondaryordercategoryname` (object)
- `ordercomponenttypedescription` (object)
- `ordercategorydescription` (object)
- `patientweight` (int64)
- `totalamount` (int64)
- `totalamountuom` (object)
- `isopenbag` (int64)
- `continueinnextdept` (int64)
- `statusdescription` (object)
- `originalamount` (int64)
- `originalrate` (int64)

**Sample Data (first row):**

- subject_id: 10005817
- hadm_id: 20626031
- stay_id: 32604416
- caregiver_id: 4793
- starttime: 2132-12-16 19:50:00
- endtime: 2132-12-16 19:51:00
- storetime: 2132-12-16 19:50:00
- itemid: 225798
- amount: 1
- amountuom: dose
- ... and 16 more columns

### outputevents.csv

**Columns (9):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `stay_id` (int64)
- `caregiver_id` (int64)
- `charttime` (object)
- `storetime` (object)
- `itemid` (int64)
- `value` (int64)
- `valueuom` (object)

**Sample Data (first row):**

- subject_id: 10002428
- hadm_id: 23473524
- stay_id: 35479615
- caregiver_id: 29441
- charttime: 2156-05-15 18:00:00
- storetime: 2156-05-15 17:42:00
- itemid: 226583
- value: 600
- valueuom: ml

### procedureevents.csv

**Columns (22):**

- `subject_id` (int64)
- `hadm_id` (int64)
- `stay_id` (int64)
- `caregiver_id` (int64)
- `starttime` (object)
- `endtime` (object)
- `storetime` (object)
- `itemid` (int64)
- `value` (int64)
- `valueuom` (object)
- `location` (object)
- `locationcategory` (object)
- `orderid` (int64)
- `linkorderid` (int64)
- `ordercategoryname` (object)
- `ordercategorydescription` (object)
- `patientweight` (int64)
- `isopenbag` (int64)
- `continueinnextdept` (int64)
- `statusdescription` (object)
- `ORIGINALAMOUNT` (int64)
- `ORIGINALRATE` (int64)

**Sample Data (first row):**

- subject_id: 10027445
- hadm_id: 26275841
- stay_id: 34499716
- caregiver_id: 10712
- starttime: 2142-07-31 01:54:00
- endtime: 2142-08-02 10:44:00
- storetime: 2142-08-02 10:44:00
- itemid: 225792
- value: 3410
- valueuom: min
- ... and 12 more columns