from database.dbFunctions import *


class TradeGoodHistory:

    def __init__(self, system, waypoint, trade_good):
        self.system = system
        self.waypoint = waypoint
        self.trade_good = trade_good
        self.good_type = None

    def get_good_type(self):
        if self.good_type is not None:
            return self.good_type
        else:
            good_history = get_market_history_from_db(self.trade_good, self.waypoint)
            if len[good_history] > 0:
                self.good_type = good_history[0]["type"]
        return self.good_type

    def show_history(self, brief=True):
        good_history = get_market_history_from_db(self.trade_good, self.waypoint)
        if len(good_history) == 0:
            return
        else:
            good_type = good_history[0]["type"]

            print("==== History of", good_type, "good", self.trade_good, "at", self.waypoint, "====")

            num_history_entries = len(good_history)
            current_entry_index = 0
            while current_entry_index < num_history_entries:

                print_this_line = False
                current_entry = good_history[current_entry_index]
                if not brief:
                    print_this_line = True
                else:
                    if current_entry_index == 0:
                        print_this_line = True
                    elif current_entry_index + 1 == num_history_entries:
                        print_this_line = True
                    else:
                        previous_entry = good_history[current_entry_index - 1]
                        next_entry = good_history[current_entry_index + 1]

                        categories = ["tradeVolume", "supply", "purchasePrice", "sellPrice", "activity"]
                        for category in categories:
                            if not (previous_entry[category] == current_entry[category] == next_entry[category]):
                                print_this_line = True

                if print_this_line:
                    if current_entry["activity"] is None:
                        print(current_entry["tradeVolume"], current_entry["supply"], current_entry["purchasePrice"], current_entry["sellPrice"], current_entry["timeStamp"])
                    else:
                        print(current_entry["tradeVolume"], current_entry["supply"], current_entry["purchasePrice"], current_entry["sellPrice"], current_entry["activity"], current_entry["timeStamp"])


                current_entry_index += 1

            print("=================================================================")
            print()


class MarketHistory:

    def __init__(self, system, waypoint):
        self.system = system
        self.waypoint = waypoint
        self.imports = []
        self.exports = []
        self.exchanges = []

        market = access_get_market(waypoint)
        for entry in market:
            good_history = TradeGoodHistory(system, waypoint, entry["symbol"])
            entry_type = entry["type"]
            if entry_type == "IMPORT":
                self.imports.append(good_history)
            elif entry_type == "EXPORT":
                self.exports.append(good_history)
            else:
                self.exchanges.append(good_history)
        self.all_goods = self.imports + self.exports + self.exchanges

    def show_history(self, brief=True):
        for good_history in self.all_goods:
            good_history.show_history(brief)

    def get_history_of_good(self, trade_good):
        for good_history in self.all_goods:
            if good_history.trade_good == trade_good:
                return good_history
        return



class SystemMarketHistory:

    def __init__(self, system_name):

        self.system_name = system_name
        markets_in_system = get_markets_from_access(system_name)
        self.market_histories = []
        for market in markets_in_system:
            market_history = MarketHistory(system_name, market["symbol"])
            self.market_histories.append(market_history)

    def get_histories_of_good(self, trade_good):
        histories = []
        for market_history in self.market_histories:
            good_history = market_history.get_history_of_good(trade_good)
            if good_history is not None:
                histories.append(good_history)
        return histories

    def show_histories_of_good(self, trade_good):
        histories = self.get_histories_of_good(trade_good)
        for good in histories:
            good.show_history()
