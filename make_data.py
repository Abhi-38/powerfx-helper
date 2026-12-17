"""Builds template-based English -> Power Fx pairs."""
import csv, json, random
random.seed(7)

# table, singular, text column, number column, date column, status column, status values, name values
S = [
 ("Employees","employee","FullName","Salary","JoinDate","Department",["HR","Finance","IT","Sales"],["Asha","Ravi","Neha","Imran"]),
 ("Orders","order","CustomerName","Amount","OrderDate","Status",["Open","Shipped","Cancelled","Pending"],["Contoso","Fabrikam","Northwind","Adatum"]),
 ("Tickets","ticket","Title","PriorityScore","CreatedDate","Status",["New","Active","Resolved","Closed"],["Login","Printer","Network","Email"]),
 ("Invoices","invoice","VendorName","Total","DueDate","PaymentStatus",["Paid","Unpaid","Overdue","Draft"],["Acme","Globex","Initech","Umbrella"]),
 ("Products","product","ProductName","Price","LaunchDate","Category",["Books","Toys","Grocery","Electronics"],["Lamp","Chair","Phone","Mug"]),
 ("Projects","project","ProjectName","Budget","StartDate","Stage",["Planning","Running","Done","OnHold"],["Atlas","Beacon","Comet","Delta"]),
 ("Leads","lead","CompanyName","DealValue","ContactDate","LeadStatus",["Hot","Warm","Cold","Won"],["Zenith","Orbit","Pioneer","Summit"]),
 ("Assets","asset","AssetName","Cost","PurchaseDate","Condition",["Good","Repair","Retired","Spare"],["Laptop","Monitor","Router","Scanner"]),
 ("Vehicles","vehicle","PlateNumber","Mileage","ServiceDate","FuelType",["Petrol","Diesel","Electric","Hybrid"],["MH12","KA05","DL08","GJ01"]),
 ("Candidates","candidate","CandidateName","ExpectedPay","AppliedDate","Round",["Screening","Technical","Managerial","Offer"],["Priya","Arjun","Divya","Sahil"]),
 ("Expenses","expense","Claimant","ClaimAmount","SpentDate","Approval",["Approved","Rejected","Submitted","Returned"],["Anil","Pooja","Vikram","Sneha"]),
 ("Shipments","shipment","Carrier","Weight","DispatchDate","Region",["North","South","East","West"],["BlueDart","DHL","FedEx","Delhivery"]),
 ("Meetings","meeting","Subject","Attendees","MeetingDate","Room",["Alpha","Beta","Gamma","Sigma"],["Standup","Review","Planning","Demo"]),
 ("Contracts","contract","ClientName","ContractValue","ExpiryDate","State",["Signed","Negotiating","Expired","Renewed"],["Vertex","Nimbus","Lumen","Quartz"]),
 # last two tables are used only for testing
 ("Bookings","booking","GuestName","Fee","CheckInDate","BookingStatus",["Confirmed","Waiting","Cancelled","Completed"],["Kiran","Meera","John","Sara"]),
 ("Courses","course","CourseName","Seats","BeginDate","Level",["Basic","Intermediate","Advanced","Expert"],["Python","Excel","Java","Design"]),
]

# id, phrasings (last one is used only for testing), formula
T = [
 ("filter_eq",["Show all {T} where {S} is {v}","Get the {T} with {S} equal to {v}","I only want {v} {T} (column {S})"],'Filter({T}, {S} = "{v}")'),
 ("filter_gt",["Show {T} with {N} above {n}","Get {T} where {N} is more than {n}","Which {T} have {N} over {n}?"],'Filter({T}, {N} > {n})'),
 ("filter_two",["Show {v} {T} (column {S}) with {N} at least {n}","Get {T} where {S} is {v} and {N} is {n} or more","I need {T} that have {S} {v} and a {N} of at least {n}"],'Filter({T}, {S} = "{v}" && {N} >= {n})'),
 ("filter_or",["Show {T} where {S} is {v} or {w}","Get {T} with {S} either {v} or {w}","List {T} whose {S} is one of {v}, {w}"],'Filter({T}, {S} = "{v}" || {S} = "{w}")'),
 ("lookup",["Find the first {one} where {X} is {name}","Get one {one} whose {X} equals {name}","Look up the {one} with {X} {name}"],'LookUp({T}, {X} = "{name}")'),
 ("lookup_col",["Get the {N} of the {one} named {name} in {X}","What is the {N} where {X} is {name} in {T}?","From {T}, return only {N} for {X} {name}"],'LookUp({T}, {X} = "{name}").{N}'),
 ("count",["Count {T} where {S} is {v}","How many {T} have {S} {v}?","Give me the number of {v} {T} (column {S})"],'CountRows(Filter({T}, {S} = "{v}"))'),
 ("sum",["Total {N} of {T} where {S} is {v}","Add up {N} for {v} {T} (column {S})","What is the sum of {N} across {T} with {S} {v}?"],'Sum(Filter({T}, {S} = "{v}"), {N})'),
 ("avg",["Average {N} of all {T}","What is the mean {N} in {T}?","Across every {one}, work out the typical (average) {N}"],'Average({T}, {N})'),
 ("max",["Highest {N} in {T}","What is the maximum {N} among {T}?","Find the biggest {N} value in {T}"],'Max({T}, {N})'),
 ("sort",["Sort {T} by {N} from high to low","Order {T} by {N} descending","List {T} with the largest {N} first"],'Sort({T}, {N}, SortOrder.Descending)'),
 ("top",["Show the top {k} {T} by {N}","Get the {k} {T} with the highest {N}","Which {k} {T} rank highest on {N}?"],'FirstN(Sort({T}, {N}, SortOrder.Descending), {k})'),
 ("search",["Filter {T} where {X} contains the text typed in txtSearch","Search {T} by {X} using txtSearch","As the user types in txtSearch, keep {T} whose {X} includes it"],'Filter({T}, txtSearch.Text in {X})'),
 ("starts",["Show {T} where {X} starts with the text in txtSearch","{T} whose {X} begins with what is in txtSearch","Prefix match on {X} of {T} using txtSearch"],'Filter({T}, StartsWith({X}, txtSearch.Text))'),
 ("create",["Create a new {one} with {X} {name} and {N} {n}","Add a {one} to {T}: {X} is {name}, {N} is {n}","Insert into {T} a record with {N} {n} and {X} {name}"],'Patch({T}, Defaults({T}), {{{X}: "{name}", {N}: {n}}})'),
 ("update",["Set {S} to {v} for the selected item of galMain in {T}","Mark the {one} selected in galMain as {v} (column {S} of {T})","Update {T}: the galMain selection should get {S} {v}"],'Patch({T}, galMain.Selected, {{{S}: "{v}"}})'),
 ("updateif",["Change {S} to {w} for all {T} where {S} is {v}","Bulk update {T}: {S} {v} becomes {w}","Every {v} {one} (column {S}) should now be {w} in {T}"],'UpdateIf({T}, {S} = "{v}", {{{S}: "{w}"}})'),
 ("removeif",["Delete all {T} where {S} is {v}","Remove every {one} with {S} {v} from {T}","Get rid of the {v} records in {T} (column {S})"],'RemoveIf({T}, {S} = "{v}")'),
 ("remove_sel",["Delete the selected item of galMain from {T}","Remove the {one} chosen in galMain from {T}","Erase whatever is highlighted in galMain out of {T}"],'Remove({T}, galMain.Selected)'),
 ("collect",["Save all {v} {T} (column {S}) into collection colData","Load {T} with {S} {v} into colData, replacing its contents","Cache the {T} whose {S} is {v} in colData from scratch"],'ClearCollect(colData, Filter({T}, {S} = "{v}"))'),
 ("distinct",["Get the unique {S} values from {T}","List distinct {S} in {T}","Which different {S} values exist in {T}?"],'Distinct({T}, {S})'),
 ("concat",["Join all {X} values of {T} with commas","Make one comma separated string of {X} from {T}","Put every {X} in {T} on a single line separated by commas"],'Concat({T}, {X}, ", ")'),
 ("overdue",["Show {T} where {D} is before today","Get {T} whose {D} has already passed","Which {T} have a {D} earlier than today?"],'Filter({T}, {D} < Today())'),
 ("lastdays",["Show {T} with {D} in the last {k} days","Get {T} whose {D} is within the past {k} days","{T} from the previous {k} days based on {D}"],'Filter({T}, {D} >= DateAdd(Today(), -{k}, TimeUnit.Days) && {D} <= Today())'),
 ("daysleft",["Days between today and the {D} of the selected item in galMain","How many days from today until galMain.Selected {D}?","Count the days remaining to the {D} of the galMain selection"],'DateDiff(Today(), galMain.Selected.{D}, TimeUnit.Days)'),
 ("label",["If {N} of ThisItem is above {n} show High, otherwise Low","Label ThisItem as High when {N} exceeds {n}, else Low","Text should read High for ThisItem {N} greater than {n} and Low if not"],'If(ThisItem.{N} > {n}, "High", "Low")'),
 ("blank",["Show an error notification if txtName is empty, else go to scrDone","When txtName is blank warn the user, otherwise navigate to scrDone","Do not move to scrDone unless txtName is filled; notify an error if missing"],'If(IsBlank(txtName.Text), Notify("Name is required", NotificationType.Error), Navigate(scrDone))'),
]

train, test, seen = [], [], set()
for si, s in enumerate(S):
    Tn, one, X, N, D, St, vals, names = s
    for tid, phr, f in T:
        for rep in range(8):
            v, w = random.sample(vals, 2)
            d = dict(T=Tn, one=one, X=X, N=N, D=D, S=St, v=v, w=w,
                     name=random.choice(names), n=random.choice([10,50,100,500,1000,5000,25000]), k=random.choice([3,5,7,10,30]))
            held_table = Tn in ("Bookings", "Courses")
            p_i = 2 if (held_table or rep >= 6) else rep % 2
            req = phr[p_i].format(**d)
            prompt = f"Table: {Tn}({X}, {N}, {D}, {St})\nRequest: {req}\nAnswer with only the Power Fx formula."
            if prompt in seen: continue
            seen.add(prompt)
            row = {"prompt": prompt, "completion": f.format(**d), "intent": tid}
            (test if p_i == 2 else train).append(row)

random.shuffle(train)
# 4 test rows per intent from unseen tables and phrasings
picked = []
for tid, *_ in T:
    pool = [r for r in test if r["intent"] == tid and r["prompt"].split("(")[0] in ("Table: Bookings","Table: Courses")]
    picked += random.sample(pool, min(4, len(pool)))

for name, rows in (("train", train), ("test", picked)):
    with open(f"{name}.csv", "w", newline="") as fh:
        w_ = csv.DictWriter(fh, ["prompt","completion","intent"]); w_.writeheader(); w_.writerows(rows)

tp = {r["prompt"] for r in train}
assert not tp & {r["prompt"] for r in picked}
assert not any("Bookings(" in r["prompt"] or "Courses(" in r["prompt"] for r in train)
print(len(train), len(picked), len(T))
for r in random.sample(train, 6) + random.sample(picked, 3): print(r["prompt"].split("\n")[1], "=>", r["completion"])
