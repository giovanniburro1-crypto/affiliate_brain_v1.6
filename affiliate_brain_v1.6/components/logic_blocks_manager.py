import sys
import importlib.util
from pathlib import Path
import pandas as pd
from datetime import datetime


class LogicBlocksManager:
    
    def __init__(self, logic_blocks_dir):
        self.logic_blocks_dir = Path(logic_blocks_dir)
        self.blocks = {}
        self.load_blocks()
    
    def load_blocks(self):
        
        block_patterns = [
            'block_1_base.py',
            'block_2_optimize.py',
            'block_3_crisis.py',
            'block_4_volatility.py',
            'block_5_scale.py',
            'block_6_payouts.py'
        ]
        
        for pattern in block_patterns:
            block_path = self.logic_blocks_dir / pattern
            
            if block_path.exists():
                try:
                    module = self._load_module(str(block_path))
                    block_num = pattern.split('_')[1]
                    self.blocks[block_num] = {
                        'name': pattern,
                        'path': block_path,
                        'module': module
                    }
                except Exception as e:
                    print(f"Error loading {pattern}: {e}")
    
    def _load_module(self, file_path):
        spec = importlib.util.spec_from_file_location(
            Path(file_path).stem,
            file_path
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    
    def run_all(self, campaign_data=None):
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'blocks_executed': 0,
            'blocks_failed': 0,
            'blocks': {}
        }
        
        block_order = ['1', '2', '3', '4', '5', '6']
        
        for block_num in block_order:
            if block_num not in self.blocks:
                continue
            
            try:
                block_info = self.blocks[block_num]
                block_result = self._execute_block(block_num, block_info, campaign_data)
                
                results['blocks'][block_num] = block_result
                results['blocks_executed'] += 1
            
            except Exception as e:
                results['blocks'][block_num] = {
                    'status': 'ERROR',
                    'error': str(e)
                }
                results['blocks_failed'] += 1
        
        return results
    
    def _execute_block(self, block_num, block_info, campaign_data):
        
        module = block_info['module']
        
        if block_num == '1':
            return self._execute_block_1(module, campaign_data)
        
        elif block_num == '2':
            return self._execute_block_2(module, campaign_data)
        
        elif block_num == '3':
            return self._execute_block_3(module, campaign_data)
        
        elif block_num == '4':
            return self._execute_block_4(module, campaign_data)
        
        elif block_num == '5':
            return self._execute_block_5(module, campaign_data)
        
        elif block_num == '6':
            return self._execute_block_6(module, campaign_data)
    
    def _execute_block_1(self, module, campaign_data):
        
        try:
            kb = module.AffiliateKnowledgeBase()
            
            results = {
                'name': 'Base Strategy',
                'status': 'OK',
                'analyses': {}
            }
            
            if campaign_data:
                stop_loss = kb.analyze_stop_loss(
                    spend=campaign_data.get('cost', 0),
                    payout=campaign_data.get('revenue', 0),
                    conversions=campaign_data.get('conversions', 0)
                )
                results['analyses']['stop_loss'] = stop_loss
                
                zacep = kb.find_zacep(
                    conversions=campaign_data.get('conversions', 0)
                )
                results['analyses']['zacep'] = zacep
                
                scaling = kb.scaling_strategy_whitelist(
                    current_bid=campaign_data.get('cpc', 0),
                    source_epc=campaign_data.get('epc', 0),
                    has_jump_monetization=campaign_data.get('has_jump', False)
                )
                results['analyses']['scaling'] = scaling
            
            return results
        
        except Exception as e:
            return {'status': 'ERROR', 'error': str(e)}
    
    def _execute_block_2(self, module, campaign_data):
        
        try:
            engine = module.AffiliateOptimizationEngine()
            
            results = {
                'name': 'Optimization Engine',
                'status': 'OK',
                'analyses': {}
            }
            
            if campaign_data:
                path_weights = campaign_data.get('path_weights', [100, 50, 100])
                traffic_share = engine.calculate_traffic_share(path_weights)
                results['analyses']['traffic_share'] = traffic_share
                
                bid_strategy = engine.determine_bid_strategy(
                    current_epc=campaign_data.get('epc', 0),
                    current_bid=campaign_data.get('cpc', 0),
                    days_running=campaign_data.get('days_running', 1)
                )
                results['analyses']['bid_strategy'] = bid_strategy
                
                testing_budget = engine.set_testing_budget()
                results['analyses']['testing_budget'] = testing_budget
            
            return results
        
        except Exception as e:
            return {'status': 'ERROR', 'error': str(e)}
    
    def _execute_block_3(self, module, campaign_data):
        
        try:
            engine = module.AffiliateBlacklistEngine()
            
            results = {
                'name': 'Crisis & Blacklist',
                'status': 'OK',
                'analyses': {}
            }
            
            if campaign_data:
                blacklist = engine.analyze_source_for_blacklist(
                    clicks=campaign_data.get('clicks', 0),
                    roi=campaign_data.get('roi', 0),
                    spend=campaign_data.get('cost', 0)
                )
                results['analyses']['blacklist'] = blacklist
                
                direct_link = engine.hypothesis_direct_link_test(
                    offer_name=campaign_data.get('offer', 'Unknown')
                )
                results['analyses']['direct_link_test'] = direct_link
                
                offers = campaign_data.get('offers', [])
                multi_offer = engine.multi_offer_strategy(offers)
                results['analyses']['multi_offer'] = multi_offer
            
            return results
        
        except Exception as e:
            return {'status': 'ERROR', 'error': str(e)}
    
    def _execute_block_4(self, module, campaign_data):
        
        try:
            engine = module.AffiliateVolatilityPhase4()
            
            results = {
                'name': 'Volatility Management',
                'status': 'OK',
                'analyses': {}
            }
            
            if campaign_data:
                daily_roi_history = campaign_data.get('daily_roi_history', [20, 15, -5])
                volatility = engine.analyze_volatility_and_budget(
                    daily_roi_history=daily_roi_history,
                    current_budget=campaign_data.get('daily_budget', 50)
                )
                results['analyses']['volatility'] = volatility
                
                deviation = engine.epc_cpc_deviation_rule(
                    offer_epc=campaign_data.get('epc', 0),
                    current_cpc=campaign_data.get('cpc', 0)
                )
                results['analyses']['deviation_rule'] = {'status': deviation}
                
                concentration = engine.probability_concentration_rule(
                    current_offer_count=campaign_data.get('offer_count', 3)
                )
                results['analyses']['concentration'] = concentration
            
            return results
        
        except Exception as e:
            return {'status': 'ERROR', 'error': str(e)}
    
    def _execute_block_5(self, module, campaign_data):
        
        try:
            engine = module.AffiliateExperimentsPhase5()
            
            results = {
                'name': 'Aggressive Scaling',
                'status': 'OK',
                'analyses': {}
            }
            
            if campaign_data:
                budget_increase = engine.calculate_aggressive_budget_increase(
                    current_budget=campaign_data.get('daily_budget', 50),
                    is_main_path_profitable=campaign_data.get('is_profitable', False)
                )
                results['analyses']['budget_increase'] = budget_increase
                
                isolation = engine.winner_isolation_strategy(
                    winner_has_unique_jump=campaign_data.get('has_unique_jump', False)
                )
                results['analyses']['winner_isolation'] = isolation
                
                outsider = engine.calculate_outsider_weight(
                    roi=campaign_data.get('roi', 0),
                    current_daily_clicks=campaign_data.get('daily_clicks', 50)
                )
                results['analyses']['outsider_weight'] = outsider
                
                lander_test = engine.evaluate_lander_test_rules(
                    spend=campaign_data.get('cost', 0),
                    payout=campaign_data.get('revenue', 0),
                    conversions=campaign_data.get('conversions', 0),
                    roi=campaign_data.get('roi', 0)
                )
                results['analyses']['lander_test'] = {'status': lander_test}
            
            return results
        
        except Exception as e:
            return {'status': 'ERROR', 'error': str(e)}
    
    def _execute_block_6(self, module, campaign_data):
        
        try:
            engine = module.AffiliatePayoutEnginePhase6()
            
            results = {
                'name': 'Payout Logic',
                'status': 'OK',
                'analyses': {}
            }
            
            if campaign_data:
                blacklist = engine.calculate_blacklist_threshold_by_payout(
                    payout=campaign_data.get('revenue', 0),
                    spend=campaign_data.get('cost', 0),
                    roi=campaign_data.get('roi', 0)
                )
                results['analyses']['blacklist_by_payout'] = blacklist
                
                scaling = engine.calculate_budget_scaling_rounded(
                    current_budget=campaign_data.get('daily_budget', 50)
                )
                results['analyses']['budget_scaling'] = scaling
                
                zacep_protect = engine.zacep_protection_strategy(
                    current_path_has_profit=campaign_data.get('path_profitable', False)
                )
                results['analyses']['zacep_protection'] = zacep_protect
                
                test_limit = engine.new_path_test_limit(
                    payout=campaign_data.get('revenue', 0)
                )
                results['analyses']['test_limit'] = test_limit
            
            return results
        
        except Exception as e:
            return {'status': 'ERROR', 'error': str(e)}
    
    def run_specific_block(self, block_num, campaign_data):
        if block_num not in self.blocks:
            return {'status': 'ERROR', 'error': f'Block {block_num} not found'}
        
        block_info = self.blocks[block_num]
        return self._execute_block(block_num, block_info, campaign_data)
    
    def get_blocks_info(self):
        return {
            'total_blocks': len(self.blocks),
            'loaded_blocks': list(self.blocks.keys()),
            'blocks': {
                num: {'name': info['name'], 'path': str(info['path'])}
                for num, info in self.blocks.items()
            }
        }